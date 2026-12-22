"""Tests for client-side wire capture (FrameRedactor + LanConfigBroadcast)."""

import asyncio
import logging
from unittest.mock import AsyncMock, MagicMock

import pytest

from givenergy_modbus.client.client import Client, FrameRedactor

# ---------------------------------------------------------------------------
# FrameRedactor — frame-aware redaction
# ---------------------------------------------------------------------------


def _make_holding_response(serial: str, *, base: int = 0, values: list[int] | None = None) -> bytes:
    """Build a wire-level ReadHoldingRegistersResponse with the given serial and values."""
    from givenergy_modbus.pdu import ReadHoldingRegistersResponse

    values = values or ([0] * 60)
    pdu = ReadHoldingRegistersResponse(
        data_adapter_serial_number="WF1234G567",
        inverter_serial_number=serial,
        base_register=base,
        register_count=len(values),
        register_values=values,
        device_address=0x32,
        padding=0x8A,
        error=False,
    )
    return pdu.encode()


def _make_input_response(serial: str, *, base: int = 0, values: list[int] | None = None) -> bytes:
    """Build a wire-level ReadInputRegistersResponse with the given serial and values."""
    from givenergy_modbus.pdu import ReadInputRegistersResponse

    values = values or ([0] * 60)
    pdu = ReadInputRegistersResponse(
        data_adapter_serial_number="WF1234G567",
        inverter_serial_number=serial,
        base_register=base,
        register_count=len(values),
        register_values=values,
        device_address=0x32,
        padding=0x8A,
        error=False,
    )
    return pdu.encode()


def test_frame_redactor_tx_redacts_request_serial():
    """TX-direction FrameRedactor decodes outgoing requests and redacts their adapter serial.

    Regression for the bug found in review: using ClientIncomingMessage for TX frames
    caused them to fall through to intact-passthrough, leaking the serial in every request.
    """
    from givenergy_modbus.pdu import ClientOutgoingMessage, ReadHoldingRegistersRequest

    req = ReadHoldingRegistersRequest(
        base_register=0,
        register_count=60,
        device_address=0x11,
        data_adapter_serial_number="WF2125G047",
    )
    frame = req.encode()
    assert b"WF2125G047" in frame  # serial is in the raw bytes before redaction

    r = FrameRedactor("tx")
    out = r.feed(frame) + r.flush()

    pdu = ClientOutgoingMessage.decode_bytes(out)
    assert pdu.data_adapter_serial_number == "WF2125G000"  # unit digits zeroed
    assert b"WF2125G047" not in out


def test_frame_redactor_redacts_envelope_serial():
    """Adapter and inverter serials in the envelope are zeroed in the re-encoded output."""
    from givenergy_modbus.pdu import ClientIncomingMessage

    frame = _make_holding_response("CE2231G454")
    r = FrameRedactor()
    out = r.feed(frame) + r.flush()

    pdu = ClientIncomingMessage.decode_bytes(out)
    # inverter serial zeroed: CE2231G000 (prefix + date kept, unit digits → 000)
    assert pdu.inverter_serial_number == "CE2231G000"
    # adapter serial also zeroed
    assert pdu.data_adapter_serial_number == "WF1234G000"
    assert len(out) == len(frame)


def test_frame_redactor_blanks_unrecognised_envelope_serial():
    r"""An envelope serial that doesn't parse as a GE serial is BLANKED, not passed through.

    Field regression (2026-07-09, first-ever write-path capture): the Gateway's
    WriteHoldingRegisterResponse envelopes carry a NUL-interrupted serial variant
    (prefix + NUL bytes + partial date + unit digits) that fails the serial pattern —
    and the envelope path used fail-open redact_serial, so the REAL unit digits leaked
    verbatim into the capture (~30 frames). The envelope has no overlapping-group concern (unlike the
    register-payload path, which must fail open), so it takes the same fail-closed
    redact_serial_strict treatment Plant.redact() already applies to these exact
    fields (#212/#214).
    """
    from givenergy_modbus.pdu import ClientIncomingMessage, WriteHoldingRegisterResponse

    pdu = WriteHoldingRegisterResponse(
        data_adapter_serial_number="WF1234G567",
        inverter_serial_number="GW\x00\x0034A567",
        register=116,
        value=81,
        device_address=0x11,
        padding=0x8A,
        error=False,
    )
    frame = pdu.encode()
    assert b"34A567" in frame  # the leak shape is on the wire pre-redaction

    r = FrameRedactor()
    out = r.feed(frame) + r.flush()

    assert b"34A567" not in out  # the live unit digits must be gone
    decoded = ClientIncomingMessage.decode_bytes(out)
    # Unrecognised envelope serial → blanked fail-closed (strict returns ""; the encoder
    # pads the fixed-width field, so no digit of the original may survive). The recognised
    # adapter serial still gets the ordinary date-preserving redaction.
    assert not any(c.isdigit() for c in decoded.inverter_serial_number)
    assert decoded.data_adapter_serial_number == "WF1234G000"
    assert len(out) == len(frame)


def test_frame_redactor_redacts_payload_inverter_serial():
    """HR(13-17) register group (inverter serial) is redacted in the register payload."""
    from givenergy_modbus.pdu import ClientIncomingMessage

    # Put a serial into HR(13-17) — these are the inverter serial registers
    # "SA2114G047" encoded as 5 big-endian register values
    serial_str = "SA2114G047"
    serial_regs = [int.from_bytes(serial_str[i * 2 : i * 2 + 2].encode("latin1"), "big") for i in range(5)]
    # Build an HR(0-59) response with the serial in slots 13-17
    values = [0] * 60
    values[13:18] = serial_regs

    frame = _make_holding_response("ZZ0000H000", base=0, values=values)
    r = FrameRedactor()
    out = r.feed(frame) + r.flush()

    pdu = ClientIncomingMessage.decode_bytes(out)
    # Reconstruct the HR(13-17) string from the redacted values
    raw = b"".join(pdu.register_values[13 + i].to_bytes(2, "big") for i in range(5))
    redacted_serial = raw.decode("latin1").replace("\x00", "").upper()
    assert redacted_serial == "SA2114G000"  # date kept, unit digits zeroed
    assert len(out) == len(frame)


def test_frame_redactor_redacts_hr8_serial_register():
    """HR(8-12) is still redacted after first_battery_serial_number was removed (#191).

    The field was dropped from the LUT, but AIO firmware stores the unit serial here
    byte-swapped (recoverable to the real serial), so HR(8-12) must stay in the
    redaction set via an explicit group. Guards against a silent privacy regression.
    """
    from givenergy_modbus.pdu import ClientIncomingMessage

    serial_str = "HC2114G047"  # AIO-style byte-swapped copy lives at HR(8-12)
    serial_regs = [int.from_bytes(serial_str[i * 2 : i * 2 + 2].encode("latin1"), "big") for i in range(5)]
    values = [0] * 60
    values[8:13] = serial_regs

    frame = _make_holding_response("ZZ0000H000", base=0, values=values)
    r = FrameRedactor()
    out = r.feed(frame) + r.flush()

    pdu = ClientIncomingMessage.decode_bytes(out)
    raw = b"".join(pdu.register_values[8 + i].to_bytes(2, "big") for i in range(5))
    redacted_serial = raw.decode("latin1").replace("\x00", "").upper()
    assert redacted_serial == "HC2114G000"  # date kept, unit digits zeroed
    assert len(out) == len(frame)


def test_frame_redactor_redacts_bmu_module_serial():
    """HV BMU per-module serial at IR(114-118) is redacted in an HV-stack frame (#375).

    The BMU serial has no LUT Def (Bmu decodes it manually), so it is only covered by
    the explicit BMU serial groups in _get_serial_groups(). FrameRedactor previously
    used a divergent serial-group builder that omitted them, leaking every HV module
    serial (0x50-0x55 stacks) from shared captures.
    """
    from givenergy_modbus.pdu import ClientIncomingMessage

    serial_str = "HY2336G680"
    serial_regs = [int.from_bytes(serial_str[i * 2 : i * 2 + 2].encode("latin1"), "big") for i in range(5)]
    # HV BMU module read: IR(60,60); serial lives at IR(114-118) → offset 54 in the block
    values = [0] * 60
    values[54:59] = serial_regs

    frame = _make_input_response("ZZ0000H000", base=60, values=values)
    assert b"HY2336G680" in frame  # present before redaction

    r = FrameRedactor()
    out = r.feed(frame) + r.flush()

    pdu = ClientIncomingMessage.decode_bytes(out)
    raw = b"".join(pdu.register_values[54 + i].to_bytes(2, "big") for i in range(5))
    redacted_serial = raw.decode("latin1").replace("\x00", "").upper()
    assert redacted_serial == "HY2336G000"  # date kept, unit digits zeroed
    assert b"HY2336G680" not in out
    assert len(out) == len(frame)


def test_frame_redactor_redacts_bcu_unit_serial():
    """HV BCU unit serial at IR(138-142) is redacted in the BCU's IR(120,60) frame (#375).

    Found by the count-to-zero sweep on a real 3ph HV capture: the BCU (0x70) carries
    its own serial in the (otherwise unmodelled) IR(120,60) block. Covered by the
    serial_number Def on BcuRegisterGetter, which auto-registers in the canonical
    serial groups.
    """
    from givenergy_modbus.pdu import ClientIncomingMessage

    serial_str = "HB2336G174"
    serial_regs = [int.from_bytes(serial_str[i * 2 : i * 2 + 2].encode("latin1"), "big") for i in range(5)]
    # BCU second block: IR(120,60); serial lives at IR(138-142) → offset 18
    values = [0] * 60
    values[18:23] = serial_regs

    frame = _make_input_response("ZZ0000H000", base=120, values=values)
    assert b"HB2336G174" in frame

    r = FrameRedactor()
    out = r.feed(frame) + r.flush()

    pdu = ClientIncomingMessage.decode_bytes(out)
    raw = b"".join(pdu.register_values[18 + i].to_bytes(2, "big") for i in range(5))
    redacted_serial = raw.decode("latin1").replace("\x00", "").upper()
    assert redacted_serial == "HB2336G000"  # date kept, unit digits zeroed
    assert b"HB2336G174" not in out


def test_frame_redactor_invalid_frame_without_identifiers_unchanged():
    """An undecodable frame with nothing serial- or IP-shaped in it comes through unchanged, not dropped."""
    # Build a syntactically valid GivEnergy MBAP wrapping an unknown function code
    import struct

    bad_inner = b"\x00" * 20  # garbage inner
    mbap = struct.pack(">HHHBB", 0x5959, 0x1, len(bad_inner) + 2, 0x1, 0x7F)
    bad_frame = mbap + bad_inner

    r = FrameRedactor()
    out = r.feed(bad_frame) + r.flush()
    # Nothing to scrub — exact same bytes
    assert out == bad_frame


def test_frame_redactor_invalid_frame_logs_warning(caplog):
    """An undecodable frame causes a WARNING log entry."""
    import struct

    bad_inner = b"\x00" * 20
    mbap = struct.pack(">HHHBB", 0x5959, 0x1, len(bad_inner) + 2, 0x1, 0x7F)
    bad_frame = mbap + bad_inner

    r = FrameRedactor()
    with caplog.at_level(logging.WARNING, logger="givenergy_modbus.client.client"):
        r.feed(bad_frame)
        r.flush()
    assert any("undecodable" in rec.message.lower() for rec in caplog.records)


def test_frame_redactor_partial_frame_held_then_emitted():
    """A frame split across two chunks is correctly reassembled before redaction."""
    frame = _make_holding_response("CE2231G454")
    # Split the frame in half — first feed returns nothing (partial), second returns the redacted frame
    r = FrameRedactor()
    mid = len(frame) // 2
    out1 = r.feed(frame[:mid])
    out2 = r.feed(frame[mid:])
    tail = r.flush()
    out = out1 + out2 + tail

    from givenergy_modbus.pdu import ClientIncomingMessage

    pdu = ClientIncomingMessage.decode_bytes(out)
    assert pdu.inverter_serial_number == "CE2231G000"
    assert len(out) == len(frame)


def test_frame_redactor_garbage_before_marker_without_identifiers_unchanged():
    """Garbage bytes before a valid frame marker, with nothing to scrub, come through unchanged."""
    garbage = b"\x00\x01\x02\x03garbage"
    frame = _make_holding_response("WF1234G567")
    r = FrameRedactor()
    out = r.feed(garbage + frame) + r.flush()
    # Garbage preserved, followed by the redacted frame
    assert out[: len(garbage)] == garbage
    assert len(out) > len(garbage)


def test_frame_redactor_lan_config_broadcast_redacted():
    """The 70-byte LAN-config broadcast from the fixture round-trips with IPs zeroed."""
    # The frame from the ems_2_inv_3_bat_a fixture (already IP-zeroed in the fixture)
    inner_hex = (
        "574f3030303047303030000000000000002c3030302e3030302e302e30302c"
        "3030302e3030302e3030302e302c3030302e3030302e302e300d0a0d0ab4f2"
    )
    full_frame = bytes.fromhex("5959000100400102") + bytes.fromhex(inner_hex)

    r = FrameRedactor()
    out = r.feed(full_frame) + r.flush()

    from givenergy_modbus.pdu.lan_config import LanConfigBroadcast, _zero_ip

    pdu = ClientIncomingMessage.decode_bytes(out)
    assert isinstance(pdu, LanConfigBroadcast)
    # IPs already zeroed in the fixture; verify idempotent
    assert pdu.ip == _zero_ip(pdu.ip)
    assert len(out) == len(full_frame)
    # The trailing 2-byte check field (0xb4f2) is preserved verbatim.
    # Its derivation does not follow the CRC16/Modbus(payload[18:], byte-swapped)
    # formula used by all other GivEnergy frames — no candidate span produces a
    # match — so it is opaque and cannot be recomputed.  The fixture was captured
    # with IPs already zeroed, so the check is already consistent with the current
    # CSV bytes; redacting a live frame with real IPs would leave the check
    # inconsistent with the rewritten CSV, but this is unavoidable without
    # understanding the dongle-firmware-private derivation.
    assert out[-2:] == full_frame[-2:]  # check bytes pass through unchanged


def _lan_config_frame(serial: bytes, pad: bytes, csv: bytes, check: bytes = b"\x12\x34") -> bytes:
    """Build a LAN-config broadcast frame (function 2) from its raw parts."""
    import struct

    inner = serial + pad + csv + check
    return struct.pack(">HHHBB", 0x5959, 0x1, len(inner) + 2, 0x1, 0x02) + inner


_LIVE_CSV_192 = b"192.168.1.50,255.255.255.0,192.168.1.254\r\n\r\n"  # 44 bytes


@pytest.mark.parametrize(
    ("pad", "csv"),
    [
        # The #668 shape: 72 bytes on the wire, no comma after the pad. The transparent
        # decoder read the '9' of "192" as the function code and gave up, so the frame
        # used to go into the capture verbatim.
        (b"\x00" * 8, _LIVE_CSV_192),
        # The #100 shape (7 zeros + comma), on both address families.
        (b"\x00" * 7 + b",", _LIVE_CSV_192),
        (b"\x00" * 7 + b",", b"10.0.0.17,255.0.0.0,10.0.0.1\r\n\r\n"),
    ],
)
def test_frame_redactor_lan_config_broadcast_redacted_whatever_the_layout(pad, csv):
    """A live broadcast is decoded and redacted whatever its pad and address (giv_tcp#668)."""
    from givenergy_modbus.pdu.lan_config import LanConfigBroadcast

    frame = _lan_config_frame(b"WO2315G123", pad, csv)
    if pad == b"\x00" * 8:
        assert len(frame) == 72  # the length reported in #668

    r = FrameRedactor()
    out = r.feed(frame) + r.flush()

    assert len(out) == len(frame)
    assert b"WO2315G123" not in out
    assert b"WO2315G000" in out
    for octet_text in (b"192.168", b"255.255", b"10.0.0"):
        assert octet_text not in out
    pdu = ClientIncomingMessage.decode_bytes(out)
    assert isinstance(pdu, LanConfigBroadcast)
    assert set(pdu.ip.replace(".", "")) == {"0"}
    assert out[8 + 10 : 8 + 10 + len(pad)] == pad  # pad carried through verbatim
    assert out[-2:] == frame[-2:]  # opaque check carried through


def test_frame_redactor_scrubs_undecodable_frame():
    """An undecodable frame fails closed: every digit is zeroed, header and length kept (giv_tcp#668)."""
    import struct

    inner = b"\x00\x01" + b"WO2315G123" + b"\x00" + b"EMS2522018" + b"\x00ip=192.168.1.50;\x00\x00"
    frame = struct.pack(">HHHBB", 0x5959, 0x1, len(inner) + 2, 0x1, 0x7F) + inner

    r = FrameRedactor()
    out = r.feed(frame) + r.flush()

    assert len(out) == len(frame)
    assert out[:8] == frame[:8]
    assert b"WO0000G000" in out and b"EMS0000000" in out
    assert b"ip=000.000.0.00;" in out


def test_frame_redactor_scrubs_garbage_split_across_reads():
    """Digits in garbage are scrubbed even when a read boundary splits a serial or IP."""
    r = FrameRedactor()
    out = r.feed(b"\x00" * 20 + b"WO2315G1") + r.feed(b"23 at 192.16") + r.feed(b"8.1.50 \x00") + r.flush()

    assert b"WO0000G000" in out
    assert b"000.000.0.00" in out and b"192" not in out


def test_frame_redactor_scrubs_flushed_tail():
    """A partial frame left at stream end is scrubbed on flush, not emitted verbatim."""
    frame = _lan_config_frame(b"WO2315G123", b"\x00" * 8, _LIVE_CSV_192)
    r = FrameRedactor()
    out = r.feed(frame[:-5]) + r.flush()  # truncated: the frame never completes

    assert len(out) == len(frame) - 5
    assert b"WO2315G123" not in out and b"192.168" not in out


def test_lan_config_redact_blanks_unrecognised_serial():
    """The broadcast's dongle serial is redacted fail-closed, like envelope serials."""
    frame = _lan_config_frame(b"XX-ODD-123", b"\x00" * 7 + b",", _LIVE_CSV_192)
    r = FrameRedactor()
    out = r.feed(frame) + r.flush()

    assert len(out) == len(frame)
    assert b"XX-ODD-123" not in out


# ---------------------------------------------------------------------------
# Client.capture_frames integration
# ---------------------------------------------------------------------------


async def test_capture_frames_tees_rx_to_sink_redacted():
    """The RX capture path redacts a valid frame's serial before passing to the sink."""
    from givenergy_modbus.pdu import ClientIncomingMessage

    client = Client(host="foo", port=4321)
    # Wire up a mock reader that yields one frame then EOF
    frame = _make_holding_response("CE2231G454")

    reader = MagicMock()
    reader.at_eof.side_effect = [False, True]
    reader.read = AsyncMock(side_effect=[frame, b""])
    client.reader = reader
    client.framer = MagicMock()
    client.framer.decode = MagicMock(return_value=_aiter([]))

    captured: list[tuple[str, bytes]] = []
    capture = asyncio.create_task(client.capture_frames(lambda d, f: captured.append((d, f)), duration=0.05))
    await asyncio.sleep(0)

    consumer = asyncio.create_task(client._task_network_consumer())
    try:
        await asyncio.sleep(0.1)
        await capture
    finally:
        consumer.cancel()
        try:
            await consumer
        except asyncio.CancelledError:
            pass

    rx_frames = [f for d, f in captured if d == "rx"]
    if rx_frames:
        out = b"".join(rx_frames)
        pdu = ClientIncomingMessage.decode_bytes(out)
        assert pdu.inverter_serial_number == "CE2231G000"

    assert client._capture_sink is None


async def test_capture_frames_refuses_concurrent_capture():
    """A second capture started while one is in flight raises immediately."""
    client = Client(host="foo", port=4321)
    client._capture_sink = lambda _d, _f: None
    with pytest.raises(RuntimeError, match="already running"):
        await client.capture_frames(lambda _d, _f: None, duration=0.01)


async def test_capture_frames_releases_sink_on_cancellation():
    """If the capture task is cancelled mid-sleep, the sink slot is freed."""
    client = Client(host="foo", port=4321)
    capture = asyncio.create_task(client.capture_frames(lambda _d, _f: None, duration=10.0))
    await asyncio.sleep(0)
    assert client._capture_sink is not None
    capture.cancel()
    try:
        await capture
    except asyncio.CancelledError:
        pass
    assert client._capture_sink is None


def test_emit_to_sink_swallows_sink_exceptions(caplog):
    """A sink callback that raises must not propagate out of the network tasks."""
    client = Client(host="foo", port=4321)

    def boom(_direction, _data):
        raise RuntimeError("sink blew up")

    client._capture_sink = boom
    with caplog.at_level(logging.ERROR, logger="givenergy_modbus.client.client"):
        client._emit_to_sink("rx", b"some redacted bytes")
    assert any("capture sink raised" in r.message for r in caplog.records)


def test_emit_to_sink_noops_without_sink_or_data():
    """No active sink, or empty data, is a silent no-op."""
    client = Client(host="foo", port=4321)
    calls = []
    client._emit_to_sink("rx", b"data")
    client._capture_sink = lambda d, f: calls.append((d, f))
    client._emit_to_sink("tx", b"")
    assert calls == []


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


async def _aiter(items):
    for item in items:
        yield item


def _aiter_wrap(items):
    async def _gen():
        for item in items:
            yield item

    return _gen()


from givenergy_modbus.pdu import ClientIncomingMessage  # noqa: E402 — used in test body


def test_frame_redactor_recovers_from_oversized_length_field():
    """A false marker whose length field exceeds 300 is emitted intact, not buffered (audit M3).

    Without a cap the redactor would wait for up to ~64 KB to complete a frame that never
    will, stalling the stream and (on flush) emitting the *unredacted* real frame behind it.
    The fix mirrors the framer's `hdr_len > 300` guard: skip the false marker and resume.
    """
    real = _make_holding_response("CE2231G454")
    bogus = bytes.fromhex("59590001") + b"\xff\xff"  # frame marker + length 0xFFFF (> 300)

    r = FrameRedactor()
    out = r.feed(bogus + real) + r.flush()

    assert b"CE2231G454" not in out, "redactor must recover and still redact the real frame"
    assert out.startswith(bogus), "the false-marker junk must pass through intact"
    assert len(out) == len(bogus) + len(real), "no bytes lost or stalled in the buffer"


# ---------------------------------------------------------------------------
# capture_frames() orchestration — setup, flush-on-close, single-capture guard
# ---------------------------------------------------------------------------


async def test_capture_frames_resets_state_on_completion():
    """capture_frames installs the sink/redactors for its duration and tears them all down."""
    client = Client(host="foo", port=4321)
    captured: list[tuple[str, bytes]] = []

    # duration=0 returns from the internal sleep immediately, then runs the finally block.
    await client.capture_frames(lambda d, f: captured.append((d, f)), duration=0)

    # The finally block must clear every capture handle so a later capture starts clean.
    assert client._capture_sink is None
    assert client._capture_redactor_rx is None
    assert client._capture_redactor_tx is None


async def test_capture_frames_flushes_held_tail_on_close(monkeypatch):
    """On close, each direction's redactor tail is flushed to the sink so trailing bytes aren't lost."""
    client = Client(host="foo", port=4321)
    emitted: list[tuple[str, bytes]] = []
    monkeypatch.setattr(client, "_emit_to_sink", lambda direction, data: emitted.append((direction, data)))

    # Force both redactors to yield a non-empty tail when flushed at close.
    monkeypatch.setattr(FrameRedactor, "flush", lambda self: b"tail-" + self._direction.encode())

    await client.capture_frames(lambda d, f: None, duration=0)

    assert ("rx", b"tail-rx") in emitted
    assert ("tx", b"tail-tx") in emitted


def test_frame_redactor_scrubs_broadcast_with_damaged_separator():
    """A broadcast whose CSV separator is corrupted no longer decodes; its IPs are still zeroed."""
    frame = bytearray(_lan_config_frame(b"WO2315G123", b"\x00" * 8, _LIVE_CSV_192))
    comma = frame.index(b",", 8 + 10 + 8)
    frame[comma] = ord(".")
    r = FrameRedactor()
    out = r.feed(bytes(frame)) + r.flush()

    assert len(out) == len(frame)
    assert not any(chr(b).isdigit() and b != ord("0") for b in out[8:])


def test_frame_redactor_scrubs_token_cut_by_short_length_field():
    """An understated MBAP length cutting the gateway IP still leaves no digit intact.

    The cut splits the IP across the frame and the bytes after it; both halves are scrubbed.
    """
    import struct

    frame = bytearray(_lan_config_frame(b"WO2315G123", b"\x00" * 8, _LIVE_CSV_192))
    cut = frame.rindex(b".") - 1  # inside the gateway's last dotted group
    struct.pack_into(">H", frame, 4, cut - 6)
    r = FrameRedactor()
    out = r.feed(bytes(frame)) + r.flush()

    assert len(out) == len(frame)
    assert not any(chr(b).isdigit() and b != ord("0") for b in out[8:])
