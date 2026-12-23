"""Tests for model-aware write safety at the Client boundary.

one_shot_command() validates every WriteHoldingRegisterRequest against the
model-specific write-safe register set (from manifest.write_safe_registers()) before
transmitting. A caller who bypasses the command mixins and hand-builds a
WriteHoldingRegisterRequest still gets rejected if the register is not valid for the
detected inverter model.

Uses dry_run=True throughout so no network transport is needed.
"""

import pytest

from givenergy_modbus.client.client import Client
from givenergy_modbus.exceptions import InvalidPduState
from givenergy_modbus.model import manifest
from givenergy_modbus.model.inverter import Model
from givenergy_modbus.model.plant import PlantCapabilities
from givenergy_modbus.pdu.write_registers import INSTALLER_WRITE_REGISTERS as PDU_INSTALLER_WRITE_REGISTERS
from givenergy_modbus.pdu.write_registers import WRITE_SAFE_REGISTERS as PDU_WRITE_SAFE_REGISTERS
from givenergy_modbus.pdu.write_registers import WriteHoldingRegisterRequest

# HR 96 = ENABLE_CHARGE — in manifest.WRITE_SAFE_SINGLE_PHASE (single-phase)
# HR 1112 = AC_CHARGE_ENABLE — in manifest.WRITE_SAFE_THREE_PHASE only
_SINGLE_PHASE_REG = 96
_THREE_PHASE_REG = 1112
# HR 1078 = BATTERY_RESERVE_SOC — three-phase-only; not in base manifest.WRITE_SAFE_SINGLE_PHASE set
_THREE_PHASE_ONLY_REG = 1078
# HR 2040 = EMS_PLANT_ENABLE — EMS-only
_EMS_REG = 2040


def _client(caps: PlantCapabilities | None) -> Client:
    c = Client("localhost", 8899)
    c.plant.capabilities = caps
    return c


def _caps(model: Model) -> PlantCapabilities:
    return PlantCapabilities(device_type=model)


# ---------------------------------------------------------------------------
# Single-phase model
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_single_phase_accepts_single_phase_register():
    client = _client(_caps(Model.HYBRID_GEN1))
    req = WriteHoldingRegisterRequest(_SINGLE_PHASE_REG, 1)
    await client.one_shot_command([req], dry_run=True)  # must not raise


@pytest.mark.asyncio
async def test_single_phase_rejects_three_phase_register():
    client = _client(_caps(Model.HYBRID_GEN1))
    req = WriteHoldingRegisterRequest(_THREE_PHASE_REG, 1)
    with pytest.raises(InvalidPduState, match=r"HR\(1112\)"):
        await client.one_shot_command([req], dry_run=True)


# HR 313/314 = BATTERY_*_LIMIT_AC — HR(300-359) AC-output config-block registers (#295). Gated on
# capabilities.has_ac_config_block at the client boundary, NOT the model-class allowlist: accepted
# only on a model that exposes the block (AC / All-in-One) and is not three-phase.
_AC_LIMIT_REGS = (313, 314)


@pytest.mark.asyncio
@pytest.mark.parametrize("model", [Model.AC, Model.ALL_IN_ONE])
async def test_ac_config_models_accept_battery_limit_ac_writes(model):
    """Models that expose the HR(300-359) block (AC, AIO) may write HR313/314 (#295)."""
    client = _client(_caps(model))
    for reg in _AC_LIMIT_REGS:
        await client.one_shot_command([WriteHoldingRegisterRequest(reg, 50)], dry_run=True)  # must not raise


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "model",
    [
        Model.HYBRID_GEN1,  # DC-coupled hybrid — lacks the AC-config block (reads time out)
        Model.AC_3PH,  # has the block but is three-phase → remaps to HR1110/1108 (not routed yet)
        Model.HYBRID_3PH,  # three-phase, no AC-config block
    ],
)
async def test_non_ac_config_models_reject_battery_limit_ac_writes(model):
    """HR313/314 must be rejected unless has_ac_config_block and not three-phase (#296 review)."""
    client = _client(_caps(model))
    for reg in _AC_LIMIT_REGS:
        with pytest.raises(InvalidPduState, match=rf"HR\({reg}\)"):
            await client.one_shot_command([WriteHoldingRegisterRequest(reg, 50)], dry_run=True)


@pytest.mark.asyncio
async def test_undetected_rejects_battery_limit_ac_writes():
    """An undetected client (no capabilities) must reject HR313/314 — conservative fallback (#296 review)."""
    client = _client(None)
    for reg in _AC_LIMIT_REGS:
        with pytest.raises(InvalidPduState, match=rf"HR\({reg}\)"):
            await client.one_shot_command([WriteHoldingRegisterRequest(reg, 50)], dry_run=True)


def test_battery_limit_ac_commands_encode():
    """The battery AC-limit command builders produce requests that encode cleanly (Gemini #296 review)."""
    from givenergy_modbus.client.commands import set_battery_charge_limit_ac, set_battery_discharge_limit_ac

    for req in set_battery_charge_limit_ac(50):
        req.encode()
    for req in set_battery_discharge_limit_ac(50):
        req.encode()


# HR 311/317 = EXPORT_PRIORITY / ENABLE_EPS — also HR(300-359) AC-output config-block registers.
# #297 folds them into the same has_ac_config_block gate as 313/314, so they no longer ride the
# universal allowlist (where DC hybrids and undetected clients accepted them).
_EXPORT_EPS_REGS = (311, 317)


def test_export_priority_eps_gated_not_universal():
    """311/317 are AC-config-gated, not in the universal or three-phase model allowlists (#297)."""
    for reg in _EXPORT_EPS_REGS:
        assert reg in manifest.WRITE_SAFE_AC_CONFIG
        assert reg not in manifest.WRITE_SAFE_SINGLE_PHASE
        assert reg not in manifest.WRITE_SAFE_THREE_PHASE


@pytest.mark.asyncio
@pytest.mark.parametrize("model", [Model.AC, Model.ALL_IN_ONE])
async def test_ac_config_models_accept_export_priority_eps_writes(model):
    """Models that expose the HR(300-359) block (AC, AIO) may write HR311/317 (#297)."""
    client = _client(_caps(model))
    for reg in _EXPORT_EPS_REGS:
        await client.one_shot_command([WriteHoldingRegisterRequest(reg, 0)], dry_run=True)  # must not raise


@pytest.mark.asyncio
@pytest.mark.parametrize("model", [Model.HYBRID_GEN1, Model.AC_3PH, Model.HYBRID_3PH])
async def test_non_ac_config_models_reject_export_priority_eps_writes(model):
    """HR311/317 must be rejected unless has_ac_config_block and not three-phase (#297)."""
    client = _client(_caps(model))
    for reg in _EXPORT_EPS_REGS:
        with pytest.raises(InvalidPduState, match=rf"HR\({reg}\)"):
            await client.one_shot_command([WriteHoldingRegisterRequest(reg, 0)], dry_run=True)


@pytest.mark.asyncio
async def test_undetected_rejects_export_priority_eps_writes():
    """An undetected client (no capabilities) must reject HR311/317 — conservative fallback (#297)."""
    client = _client(None)
    for reg in _EXPORT_EPS_REGS:
        with pytest.raises(InvalidPduState, match=rf"HR\({reg}\)"):
            await client.one_shot_command([WriteHoldingRegisterRequest(reg, 0)], dry_run=True)


# ---------------------------------------------------------------------------
# Battery pause mode / slot (HR 318-320) — model- and firmware-gated
# ---------------------------------------------------------------------------


def _pause_mode_requests():
    from givenergy_modbus.client.commands import set_battery_pause_mode
    from givenergy_modbus.model.battery import BatteryPauseMode

    return set_battery_pause_mode(BatteryPauseMode.PAUSE_DISCHARGE)


def _pause_slot_requests():
    from datetime import time as dt_time

    from givenergy_modbus.client.commands import set_pause_slot
    from givenergy_modbus.model import TimeSlot

    return set_pause_slot(TimeSlot(dt_time(16, 0), dt_time(19, 0)))


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("model", "arm_fw"),
    [
        (Model.ALL_IN_ONE, None),
        (Model.AC, 200),
        (Model.HYBRID_GEN1, 187),
        (Model.HYBRID_GEN2, 920),
        (Model.HYBRID_GEN2, None),  # model-level row, like the All-in-One
        (Model.HYBRID_GEN3, 316),
    ],
)
async def test_pause_mode_accepted_on_gated_models(model, arm_fw):
    """The pause-mode command clears the client gate where the manifest allows HR318."""
    client = _client(PlantCapabilities(device_type=model, arm_firmware_version=arm_fw))
    await client.one_shot_command(_pause_mode_requests(), dry_run=True)  # must not raise


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("model", "arm_fw"),
    [
        (Model.AC, 199),  # below the AC gate
        (Model.AC, None),  # firmware unknown → fail closed
        (Model.HYBRID_GEN1, 186),  # below the Gen 1 real-time-control release
        (Model.HYBRID_GEN1, None),
        (Model.HYBRID_GEN3, 315),  # either side of the only firmware with evidence
        (Model.HYBRID_GEN3, 317),
        (Model.HYBRID_GEN3, None),
        (Model.HYBRID_HV_GEN3, 999),
        (Model.GATEWAY, 999),
        (Model.HYBRID_3PH, 999),  # three-phase has no pause function
        (Model.EMS, 999),
    ],
)
async def test_pause_mode_rejected_off_gate(model, arm_fw):
    client = _client(PlantCapabilities(device_type=model, arm_firmware_version=arm_fw))
    with pytest.raises(InvalidPduState, match=r"HR\(318\)"):
        await client.one_shot_command(_pause_mode_requests(), dry_run=True)


@pytest.mark.asyncio
async def test_undetected_rejects_pause_mode():
    with pytest.raises(InvalidPduState, match=r"HR\(318\)"):
        await _client(None).one_shot_command(_pause_mode_requests(), dry_run=True)


@pytest.mark.asyncio
@pytest.mark.parametrize(("model", "arm_fw"), [(Model.ALL_IN_ONE, None), (Model.HYBRID_GEN3, 316)])
async def test_pause_slot_accepted_on_gated_models(model, arm_fw):
    client = _client(PlantCapabilities(device_type=model, arm_firmware_version=arm_fw))
    await client.one_shot_command(_pause_slot_requests(), dry_run=True)  # must not raise


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("model", "arm_fw"), [(Model.HYBRID_GEN3, 315), (Model.HYBRID_GEN3, 317), (Model.HYBRID_GEN3, None)]
)
async def test_pause_slot_rejected_off_gate(model, arm_fw):
    client = _client(PlantCapabilities(device_type=model, arm_firmware_version=arm_fw))
    with pytest.raises(InvalidPduState, match=r"HR\(319\)"):
        await client.one_shot_command(_pause_slot_requests(), dry_run=True)


@pytest.mark.asyncio
@pytest.mark.parametrize(("model", "arm_fw"), [(Model.AC, 200), (Model.HYBRID_GEN1, 449)])
async def test_pause_slot_rejected_where_only_mode_is_confirmed(model, arm_fw):
    """AC has no pause slot; the Gen 1 slot is unconfirmed — mode is allowed, slot is not."""
    client = _client(PlantCapabilities(device_type=model, arm_firmware_version=arm_fw))
    with pytest.raises(InvalidPduState, match=r"HR\(319\)"):
        await client.one_shot_command(_pause_slot_requests(), dry_run=True)


@pytest.mark.asyncio
async def test_installer_command_applies_the_same_pause_gate():
    """installer_command() shares _resolve_write_safe(), so the firmware gate holds there too."""
    ok = _client(PlantCapabilities(device_type=Model.HYBRID_GEN1, arm_firmware_version=187))
    await ok.installer_command(_pause_mode_requests(), dry_run=True)  # must not raise
    below = _client(PlantCapabilities(device_type=Model.HYBRID_GEN1, arm_firmware_version=186))
    with pytest.raises(InvalidPduState, match=r"HR\(318\)"):
        await below.installer_command(_pause_mode_requests(), dry_run=True)


def test_pause_commands_encode():
    """Gate 2 (the PDU allowlist) admits the pause registers — encode, not just construct."""
    for req in _pause_mode_requests() + _pause_slot_requests():
        req.encode()


# Charge slot 2 on 10-slot models: HR(243/244), not HR(31/32) (giv_tcp#619)
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_ten_slot_charge_slot_2_write_goes_to_243_244():
    from datetime import time as dt_time

    from givenergy_modbus.model import TimeSlot
    from givenergy_modbus.model.inverter import SinglePhaseInverter
    from givenergy_modbus.model.register import HR
    from givenergy_modbus.model.register_cache import RegisterCache

    inverter = SinglePhaseInverter.from_register_cache(RegisterCache({HR(0): 0x8001, HR(21): 620}))
    reqs = inverter.set_charge_slot(2, TimeSlot(dt_time(1, 30), dt_time(4, 30)))
    assert [(r.register, r.value) for r in reqs] == [(243, 130), (244, 430)]
    client = _client(PlantCapabilities(device_type=Model.ALL_IN_ONE, arm_firmware_version=620))
    await client.one_shot_command(reqs, dry_run=True)  # must not raise
    for req in reqs:
        req.encode()  # Gate 2 admits 243/244


@pytest.mark.asyncio
async def test_ten_slot_rejects_legacy_charge_slot_2_registers():
    """HR(31/32) isn't slot 2 on 10-slot firmware; a hand-built write there is refused."""
    client = _client(PlantCapabilities(device_type=Model.HYBRID_GEN3, arm_firmware_version=303))
    with pytest.raises(InvalidPduState, match=r"HR\(31\)"):
        await client.one_shot_command([WriteHoldingRegisterRequest(31, 130)], dry_run=True)


@pytest.mark.asyncio
async def test_two_slot_rejects_243_244():
    client = _client(PlantCapabilities(device_type=Model.HYBRID_GEN1, arm_firmware_version=449))
    with pytest.raises(InvalidPduState, match=r"HR\(243\)"):
        await client.one_shot_command([WriteHoldingRegisterRequest(243, 130)], dry_run=True)


# ---------------------------------------------------------------------------
# Three-phase AC charge/discharge power rate (HR 1110 / 1108)
# ---------------------------------------------------------------------------

_TPH_AC_LIMIT_REGS = (1110, 1108)


@pytest.mark.asyncio
@pytest.mark.parametrize("model", [Model.HYBRID_3PH, Model.AC_3PH])
async def test_three_phase_accepts_ac_limit_writes(model):
    from givenergy_modbus.model.inverter_threephase import ThreePhaseInverter
    from givenergy_modbus.model.register_cache import RegisterCache

    inverter = ThreePhaseInverter.from_register_cache(RegisterCache())
    reqs = inverter.set_battery_charge_limit_ac(40) + inverter.set_battery_discharge_limit_ac(60)
    assert [(r.register, r.value) for r in reqs] == [(1110, 40), (1108, 60)]
    await _client(_caps(model)).one_shot_command(reqs, dry_run=True)  # must not raise
    for req in reqs:
        req.encode()  # Gate 2 already admitted 1108/1110


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "model",
    [
        Model.HYBRID_GEN1,
        Model.AC,
        Model.ALL_IN_ONE,
        Model.HYBRID_HV_GEN3,
        Model.EMS,
        # Three-phase-decoded but without evidence for HR 1110/1108: GivTCP writes the
        # All in One-HY's rate at HR 313/314 (giv_tcp#630/#645) and refuses AIO_COMMERCIAL.
        Model.ALL_IN_ONE_HYBRID,
        Model.AIO_COMMERCIAL,
    ],
)
async def test_non_three_phase_rejects_three_phase_ac_limit_writes(model):
    for reg in _TPH_AC_LIMIT_REGS:
        with pytest.raises(InvalidPduState, match=rf"HR\({reg}\)"):
            await _client(_caps(model)).one_shot_command([WriteHoldingRegisterRequest(reg, 50)], dry_run=True)


@pytest.mark.asyncio
async def test_undetected_rejects_three_phase_ac_limit_writes():
    for reg in _TPH_AC_LIMIT_REGS:
        with pytest.raises(InvalidPduState, match=rf"HR\({reg}\)"):
            await _client(None).one_shot_command([WriteHoldingRegisterRequest(reg, 50)], dry_run=True)


@pytest.mark.parametrize("bad", [0, 101, -1, True, 2.5])
def test_three_phase_ac_limit_bounds(bad):
    from givenergy_modbus.client.commands import set_battery_charge_limit_ac_3ph, set_battery_discharge_limit_ac_3ph

    for fn in (set_battery_charge_limit_ac_3ph, set_battery_discharge_limit_ac_3ph):
        with pytest.raises(ValueError):
            fn(bad)


# ---------------------------------------------------------------------------
# Gateway: single-phase set plus the rate pair HR313/314, written via plant.inverter
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_gateway_accepts_rate_pair_via_inverter_commands():
    from givenergy_modbus.client.commands import set_battery_charge_limit_ac, set_battery_discharge_limit_ac

    reqs = set_battery_charge_limit_ac(60) + set_battery_discharge_limit_ac(80)
    gaaa0014 = PlantCapabilities(device_type=Model.GATEWAY, arm_firmware_version=14)
    await _client(gaaa0014).one_shot_command(reqs, dry_run=True)  # must not raise
    for req in reqs:
        req.encode()


@pytest.mark.asyncio
@pytest.mark.parametrize("arm_fw", [13, None])
async def test_gateway_refuses_rate_pair_without_firmware_evidence(arm_fw):
    """Only GAAA0014 is evidenced; GAAA0013 (deployed, giv_tcp#723) or unknown firmware is refused."""
    caps = PlantCapabilities(device_type=Model.GATEWAY, arm_firmware_version=arm_fw)
    with pytest.raises(InvalidPduState, match=r"HR\(313\)"):
        await _client(caps).one_shot_command([WriteHoldingRegisterRequest(313, 60)], dry_run=True)


@pytest.mark.asyncio
@pytest.mark.parametrize("reg", [311, 317])
async def test_gateway_rejects_other_ac_config_writes(reg):
    with pytest.raises(InvalidPduState, match=rf"HR\({reg}\)"):
        await _client(_caps(Model.GATEWAY)).one_shot_command([WriteHoldingRegisterRequest(reg, 0)], dry_run=True)


@pytest.mark.asyncio
async def test_gateway_ten_slot_writes():
    """Slots 3-10, slot 2 at HR(243/244) and per-slot targets, through plant.inverter's slot map."""
    from datetime import time as dt_time

    from givenergy_modbus.model import TimeSlot
    from givenergy_modbus.model.inverter import SinglePhaseInverter
    from givenergy_modbus.model.register import HR
    from givenergy_modbus.model.register_cache import RegisterCache

    gw = SinglePhaseInverter.from_register_cache(RegisterCache({HR(0): 0x7001, HR(21): 14}))
    reqs = gw.set_charge_slot(2, TimeSlot(dt_time(1, 0), dt_time(4, 0))) + gw.set_discharge_slot(5, None)
    reqs += gw.set_charge_slot_target_soc(2, 80)
    assert [r.register for r in reqs] == [243, 244, 282, 283, 245]
    client = _client(PlantCapabilities(device_type=Model.GATEWAY, arm_firmware_version=14))
    await client.one_shot_command(reqs, dry_run=True)  # must not raise
    for req in reqs:
        req.encode()
    with pytest.raises(InvalidPduState, match=r"HR\(31\)"):
        await client.one_shot_command([WriteHoldingRegisterRequest(31, 100)], dry_run=True)


@pytest.mark.asyncio
async def test_gateway_keeps_single_phase_controls():
    """Unchanged from the old fallthrough: e.g. enable discharge (HR59), charge slot 1 (HR94/95)."""
    reqs = [WriteHoldingRegisterRequest(59, 1), WriteHoldingRegisterRequest(94, 130)]
    await _client(_caps(Model.GATEWAY)).one_shot_command(reqs, dry_run=True)  # must not raise


# ---------------------------------------------------------------------------
# Three-phase model
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_three_phase_accepts_three_phase_register():
    client = _client(_caps(Model.HYBRID_3PH))
    req = WriteHoldingRegisterRequest(_THREE_PHASE_REG, 1)
    await client.one_shot_command([req], dry_run=True)  # must not raise


@pytest.mark.asyncio
async def test_three_phase_rejects_single_phase_register():
    client = _client(_caps(Model.HYBRID_3PH))
    req = WriteHoldingRegisterRequest(_SINGLE_PHASE_REG, 1)
    with pytest.raises(InvalidPduState, match=r"HR\(96\)"):
        await client.one_shot_command([req], dry_run=True)


# ---------------------------------------------------------------------------
# Undetected model (capabilities not set) — conservative fallback
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_undetected_accepts_single_phase_register():
    client = _client(None)
    req = WriteHoldingRegisterRequest(_SINGLE_PHASE_REG, 1)
    await client.one_shot_command([req], dry_run=True)  # must not raise


@pytest.mark.asyncio
async def test_undetected_rejects_three_phase_only_register():
    client = _client(None)
    req = WriteHoldingRegisterRequest(_THREE_PHASE_ONLY_REG, 1)
    with pytest.raises(InvalidPduState, match=r"HR\(1078\)"):
        await client.one_shot_command([req], dry_run=True)


# ---------------------------------------------------------------------------
# EMS model
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_ems_accepts_ems_register():
    client = _client(_caps(Model.EMS))
    req = WriteHoldingRegisterRequest(_EMS_REG, 1)
    await client.one_shot_command([req], dry_run=True)  # must not raise


@pytest.mark.asyncio
async def test_ems_rejects_inverter_register():
    client = _client(_caps(Model.EMS))
    req = WriteHoldingRegisterRequest(_SINGLE_PHASE_REG, 1)
    with pytest.raises(InvalidPduState, match=r"HR\(96\)"):
        await client.one_shot_command([req], dry_run=True)


# ---------------------------------------------------------------------------
# dry_run=False path still validates (just also transmits, so we only test
# the synchronous validation part; actual transmission would need a live socket)
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_validation_fires_before_transmit():
    """Rejected register raises immediately — before any network I/O."""
    client = _client(_caps(Model.HYBRID_GEN1))
    req = WriteHoldingRegisterRequest(_THREE_PHASE_REG, 1)
    # Even without dry_run, InvalidPduState must be raised (no network needed
    # because the raise happens before execute() is called).
    with pytest.raises(InvalidPduState):
        await client.one_shot_command([req])


@pytest.mark.asyncio
async def test_dry_run_validates_value_bounds():
    """A model-allowed register with an out-of-range value is rejected in dry_run.

    dry_run must run the same PDU validation (ensure_valid_state) the live encode
    path runs, otherwise a dry run can pass for a request real execution rejects.
    """
    client = _client(_caps(Model.HYBRID_GEN1))
    # HR 96 is model-allowed, but 70000 > 0xFFFF — only ensure_valid_state catches it.
    req = WriteHoldingRegisterRequest(_SINGLE_PHASE_REG, 70000)
    with pytest.raises(InvalidPduState, match=r"16-bit"):
        await client.one_shot_command([req], dry_run=True)


@pytest.mark.asyncio
async def test_dry_run_false_calls_execute(monkeypatch):
    """When dry_run=False and all registers are valid, execute() is called."""
    client = _client(_caps(Model.HYBRID_GEN1))
    req = WriteHoldingRegisterRequest(_SINGLE_PHASE_REG, 1)
    calls = []

    async def fake_execute(requests, timeout, retries, retry_delay):
        calls.append(requests)

    monkeypatch.setattr(client, "execute", fake_execute)
    await client.one_shot_command([req])
    assert len(calls) == 1 and calls[0] == [req]


# ---------------------------------------------------------------------------
# Sanity: register sets are consistent with expectations
# ---------------------------------------------------------------------------


def test_single_phase_reg_in_base_set():
    assert _SINGLE_PHASE_REG in manifest.WRITE_SAFE_SINGLE_PHASE


def test_three_phase_reg_not_in_base_set():
    assert _THREE_PHASE_REG not in manifest.WRITE_SAFE_SINGLE_PHASE


def test_three_phase_reg_in_three_phase_set():
    assert _THREE_PHASE_REG in manifest.WRITE_SAFE_THREE_PHASE


def test_single_phase_reg_not_in_three_phase_set():
    assert _SINGLE_PHASE_REG not in manifest.WRITE_SAFE_THREE_PHASE


def test_ems_reg_in_ems_set():
    assert _EMS_REG in manifest.WRITE_SAFE_EMS


def test_ems_reg_not_in_base_set():
    assert _EMS_REG not in manifest.WRITE_SAFE_SINGLE_PHASE


def test_ems_set_covers_full_range():
    assert manifest.WRITE_SAFE_EMS == frozenset({2040, *range(2044, 2072), 2073})  # 2072 (car charge mode) excluded


# ---------------------------------------------------------------------------
# Encode-path drift guard: every model command set must be a subset of the PDU
# allowlist, else ensure_valid_state()/encode() would reject a model-"safe"
# register at transmit time. Encoding an EMS request exercises that path directly.
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "command_set",
    [
        manifest.WRITE_SAFE_SINGLE_PHASE,
        manifest.WRITE_SAFE_THREE_PHASE,
        manifest.WRITE_SAFE_EMS,
    ],
)
def test_model_command_set_subset_of_pdu_allowlist(command_set):
    assert command_set <= PDU_WRITE_SAFE_REGISTERS


def test_ems_write_request_encodes():
    """An EMS write encodes cleanly — ensure_valid_state() accepts the register."""
    WriteHoldingRegisterRequest(_EMS_REG, 1).encode()


# ---------------------------------------------------------------------------
# Installer tier
# ---------------------------------------------------------------------------

# HR 308 = Battery Nominal Power — in INSTALLER_WRITE_REGISTERS, not WRITE_SAFE_REGISTERS
_INSTALLER_REG = 308
# HR 5004 = Restore Factory Defaults — destructive installer register
_INSTALLER_DESTRUCTIVE_REG = 5004


@pytest.mark.asyncio
async def test_installer_command_accepts_installer_register():
    """installer_command() admits installer-flagged requests for installer registers."""
    client = _client(_caps(Model.HYBRID_GEN1))
    req = WriteHoldingRegisterRequest(_INSTALLER_REG, 5000, installer=True)
    await client.installer_command([req], dry_run=True)  # must not raise


@pytest.mark.asyncio
async def test_one_shot_command_rejects_installer_flagged_request():
    """one_shot_command() always rejects installer-flagged requests."""
    client = _client(_caps(Model.HYBRID_GEN1))
    req = WriteHoldingRegisterRequest(_INSTALLER_REG, 5000, installer=True)
    with pytest.raises(InvalidPduState, match="installer_command"):
        await client.one_shot_command([req], dry_run=True)


@pytest.mark.asyncio
async def test_installer_command_rejects_non_installer_register_without_installer_flag():
    """installer_command() still rejects a non-installer register not in model_safe."""
    client = _client(_caps(Model.HYBRID_GEN1))
    # HR 1112 = AC_CHARGE_ENABLE — three-phase only; not in single-phase model_safe
    req = WriteHoldingRegisterRequest(1112, 1)
    with pytest.raises(InvalidPduState, match=r"HR\(1112\)"):
        await client.installer_command([req], dry_run=True)


def test_installer_flag_excluded_from_eq():
    """Installer flag is excluded from __eq__ — two requests differing only in installer compare equal."""
    req_normal = WriteHoldingRegisterRequest(_SINGLE_PHASE_REG, 1)
    req_installer = WriteHoldingRegisterRequest(_SINGLE_PHASE_REG, 1, installer=True)
    assert req_normal == req_installer


def test_installer_request_encodes_same_as_normal(monkeypatch):
    """Installer flag is non-wire — encoded bytes are identical to a normal request."""
    monkeypatch.setattr(WriteHoldingRegisterRequest, "ensure_valid_state", lambda self: None)
    req_normal = WriteHoldingRegisterRequest(_INSTALLER_REG, 5000, installer=False)
    req_installer = WriteHoldingRegisterRequest(_INSTALLER_REG, 5000, installer=True)
    assert req_normal.encode() == req_installer.encode()


def test_request_defaults_to_installer_false():
    """WriteHoldingRegisterRequest defaults to installer=False (wire decode path)."""
    req = WriteHoldingRegisterRequest(_SINGLE_PHASE_REG, 1)
    assert not req.installer


def test_installer_write_safe_disjoint():
    """INSTALLER_WRITE_REGISTERS and WRITE_SAFE_REGISTERS must be disjoint."""
    assert PDU_INSTALLER_WRITE_REGISTERS.isdisjoint(PDU_WRITE_SAFE_REGISTERS)


def test_installer_reg_not_in_write_safe():
    assert _INSTALLER_REG not in PDU_WRITE_SAFE_REGISTERS


def test_installer_reg_in_installer_set():
    assert _INSTALLER_REG in PDU_INSTALLER_WRITE_REGISTERS


def test_destructive_reg_in_installer_set():
    assert _INSTALLER_DESTRUCTIVE_REG in PDU_INSTALLER_WRITE_REGISTERS


# --- Bounds-validating wrapper tests ---


def test_set_battery_max_charge_pct_valid():
    from givenergy_modbus.client.commands import set_battery_max_charge_pct

    reqs = set_battery_max_charge_pct(80)
    assert len(reqs) == 1 and reqs[0].installer and reqs[0].value == 80


def test_set_battery_max_charge_pct_out_of_range():
    from givenergy_modbus.client.commands import set_battery_max_charge_pct

    with pytest.raises(ValueError, match="20"):
        set_battery_max_charge_pct(10)


def test_set_smart_load_control_soc_valid():
    from givenergy_modbus.client.commands import set_smart_load_control_soc

    reqs = set_smart_load_control_soc(75)
    assert reqs[0].installer and reqs[0].value == 75


def test_set_smart_load_control_soc_out_of_range():
    from givenergy_modbus.client.commands import set_smart_load_control_soc

    with pytest.raises(ValueError, match="50"):
        set_smart_load_control_soc(40)


def test_set_generator_control_soc_valid():
    from givenergy_modbus.client.commands import set_generator_control_soc

    reqs = set_generator_control_soc(50)
    assert reqs[0].installer and reqs[0].value == 50


def test_set_generator_control_soc_out_of_range():
    from givenergy_modbus.client.commands import set_generator_control_soc

    with pytest.raises(ValueError, match="10"):
        set_generator_control_soc(5)


# --- Destructive wrapper tests ---


def test_reset_energy_totals_requires_confirm():
    from givenergy_modbus.client.commands import reset_energy_totals

    with pytest.raises(ValueError, match="confirm=True"):
        reset_energy_totals()


def test_reset_energy_totals_with_confirm():
    from givenergy_modbus.client.commands import reset_energy_totals

    reqs = reset_energy_totals(confirm=True)
    assert len(reqs) == 1 and reqs[0].installer and reqs[0].value == 1


def test_restore_factory_defaults_requires_confirm():
    from givenergy_modbus.client.commands import restore_factory_defaults

    with pytest.raises(ValueError, match="confirm=True"):
        restore_factory_defaults()


def test_restore_factory_defaults_with_confirm():
    from givenergy_modbus.client.commands import restore_factory_defaults

    reqs = restore_factory_defaults(confirm=True)
    assert reqs[0].installer and reqs[0].value == 1


def test_enable_black_start_requires_confirm():
    from givenergy_modbus.client.commands import enable_black_start

    with pytest.raises(ValueError, match="confirm=True"):
        enable_black_start()


def test_three_phase_factory_reset_requires_confirm():
    from givenergy_modbus.client.commands import three_phase_factory_reset

    with pytest.raises(ValueError, match="confirm=True"):
        three_phase_factory_reset()


def test_three_phase_factory_reset_with_confirm():
    from givenergy_modbus.client.commands import three_phase_factory_reset

    reqs = three_phase_factory_reset(confirm=True)
    assert len(reqs) == 1 and reqs[0].installer and reqs[0].value == 1


def test_enable_black_start_with_confirm():
    from givenergy_modbus.client.commands import enable_black_start

    reqs = enable_black_start(confirm=True)
    assert len(reqs) == 1 and reqs[0].installer and reqs[0].value == 1


# --- Boolean enable installer wrappers ---


@pytest.mark.parametrize(
    "fn_name,reg",
    [
        ("set_anti_islanding_detection", 115),
        ("set_grid_import_limit_enabled", 102),
        ("set_enable_plant_mode", 300),
        ("set_enable_micro_grid", 332),
        ("set_enable_ev_charger", 333),
        ("set_enable_generator", 343),
        ("set_enable_smart_load", 540),
        ("set_enable_export_limit_3ph", 1103),
        ("set_enable_import_limit_3ph", 1131),
        ("set_peak_shaving_export_limit_enabled", 20000),
        ("set_peak_shaving_enabled", 20002),
    ],
)
def test_boolean_enable_installer_wrappers(fn_name, reg):
    import givenergy_modbus.client.commands as cmds

    fn = getattr(cmds, fn_name)
    for enabled in (True, False):
        reqs = fn(enabled)
        assert len(reqs) == 1
        assert reqs[0].installer
        assert reqs[0].value == int(enabled)
        assert reqs[0].register == reg


# --- Integer installer wrappers ---


def test_set_battery_nominal_power():
    from givenergy_modbus.client.commands import set_battery_nominal_power

    reqs = set_battery_nominal_power(5000)
    assert len(reqs) == 1 and reqs[0].installer and reqs[0].value == 5000


def test_set_battery_nominal_current():
    from givenergy_modbus.client.commands import set_battery_nominal_current

    reqs = set_battery_nominal_current(100)
    assert len(reqs) == 1 and reqs[0].installer and reqs[0].value == 100


# --- Bounded installer wrappers not yet covered ---


def test_set_export_power_rate_valid():
    from givenergy_modbus.client.commands import set_export_power_rate
    from givenergy_modbus.pdu.write_registers import INSTALLER_WRITE_REGISTERS

    reqs = set_export_power_rate(50)
    assert len(reqs) == 1
    assert reqs[0].installer
    assert reqs[0].register == 1063
    assert reqs[0].value == 500  # native 0.1% units: 50% → raw 500
    # 0.1% resolution is honoured, and the register is gated installer-tier.
    assert set_export_power_rate(33.3)[0].value == 333
    assert 1063 in INSTALLER_WRITE_REGISTERS


def test_set_export_power_rate_out_of_range():
    from givenergy_modbus.client.commands import set_export_power_rate

    with pytest.raises(ValueError, match=r"\[0-100\]"):
        set_export_power_rate(101)
    with pytest.raises(ValueError, match=r"\[0-100\]"):
        set_export_power_rate(-1)


def test_set_ev_charger_soc_limit_valid():
    from givenergy_modbus.client.commands import set_ev_charger_soc_limit

    reqs = set_ev_charger_soc_limit(80)
    assert reqs[0].installer and reqs[0].value == 80


def test_set_ev_charger_soc_limit_out_of_range():
    from givenergy_modbus.client.commands import set_ev_charger_soc_limit

    with pytest.raises(ValueError, match="0"):
        set_ev_charger_soc_limit(101)


def test_set_generator_start_soc_valid():
    from givenergy_modbus.client.commands import set_generator_start_soc

    reqs = set_generator_start_soc(20)
    assert reqs[0].installer and reqs[0].value == 20


def test_set_generator_start_soc_out_of_range():
    from givenergy_modbus.client.commands import set_generator_start_soc

    with pytest.raises(ValueError, match="0"):
        set_generator_start_soc(101)


def test_set_generator_stop_soc_valid():
    from givenergy_modbus.client.commands import set_generator_stop_soc

    reqs = set_generator_stop_soc(80)
    assert reqs[0].installer and reqs[0].value == 80


def test_set_generator_stop_soc_out_of_range():
    from givenergy_modbus.client.commands import set_generator_stop_soc

    with pytest.raises(ValueError, match="0"):
        set_generator_stop_soc(101)


def test_set_general_load_control_soc_valid():
    from givenergy_modbus.client.commands import set_general_load_control_soc

    reqs = set_general_load_control_soc(75)
    assert reqs[0].installer and reqs[0].value == 75


def test_set_general_load_control_soc_out_of_range():
    from givenergy_modbus.client.commands import set_general_load_control_soc

    with pytest.raises(ValueError, match="50"):
        set_general_load_control_soc(40)


# --- installer_command() model-variant paths ---


@pytest.mark.asyncio
async def test_installer_command_ems_model():
    """installer_command() uses EMS register set for EMS model."""
    client = _client(_caps(Model.EMS))
    req = WriteHoldingRegisterRequest(_INSTALLER_REG, 5000, installer=True)
    await client.installer_command([req], dry_run=True)  # must not raise


@pytest.mark.asyncio
async def test_installer_command_three_phase_model():
    """installer_command() uses three-phase register set for three-phase models."""
    client = _client(_caps(Model.HYBRID_3PH))
    req = WriteHoldingRegisterRequest(_INSTALLER_REG, 5000, installer=True)
    await client.installer_command([req], dry_run=True)  # must not raise


@pytest.mark.asyncio
async def test_installer_command_ac_config_model():
    """installer_command() unions AC-config registers for AC-capable non-three-phase models."""
    client = _client(_caps(Model.AC))
    req = WriteHoldingRegisterRequest(_INSTALLER_REG, 5000, installer=True)
    await client.installer_command([req], dry_run=True)  # must not raise


@pytest.mark.asyncio
async def test_installer_command_dry_run_false_calls_execute(monkeypatch):
    """When dry_run=False and all registers valid, execute() is called."""
    client = _client(_caps(Model.HYBRID_GEN1))
    req = WriteHoldingRegisterRequest(_INSTALLER_REG, 5000, installer=True)
    calls = []

    async def fake_execute(requests, timeout, retries, retry_delay):
        calls.append(requests)

    monkeypatch.setattr(client, "execute", fake_execute)
    await client.installer_command([req])
    assert len(calls) == 1


@pytest.mark.asyncio
async def test_installer_command_rejects_installer_register_without_flag():
    """installer_command() rejects an installer register if installer=True is not set.

    Without the flag, effective_safe = model_safe (which lacks HR308), so the
    request is rejected before any PDU validation.
    """
    client = _client(_caps(Model.HYBRID_GEN1))
    req = WriteHoldingRegisterRequest(_INSTALLER_REG, 5000)  # installer=False (default)
    with pytest.raises(InvalidPduState, match=r"HR\(308\)"):
        await client.installer_command([req], dry_run=True)


# --- Grid protection setters (HR63-83) ---


@pytest.mark.parametrize(
    "fn_name,hr,good_voltage",
    [
        ("set_v_ac_low_limit_trip", 63, 200.0),
        ("set_v_ac_high_limit_trip", 64, 270.0),
        ("set_v_ac_low_limit_reconnect", 71, 185.0),
        ("set_v_ac_high_limit_reconnect", 72, 260.0),
        ("set_v_ac_low_limit_grid", 79, 175.0),
        ("set_v_ac_high_limit_grid", 80, 285.0),
        ("set_v_ac_10min_protect", 83, 270.0),
    ],
)
def test_grid_protection_voltage_setter(fn_name, hr, good_voltage):
    import importlib

    fn = getattr(importlib.import_module("givenergy_modbus.client.commands"), fn_name)

    # confirm=False (default) raises
    with pytest.raises(ValueError, match="confirm=True"):
        fn(good_voltage)

    # Mid-range value accepted, installer flag set, correct register, encodes cleanly
    reqs = fn(good_voltage, confirm=True)
    assert len(reqs) == 1
    assert reqs[0].installer
    assert reqs[0].register == hr
    assert reqs[0].value == round(good_voltage * 10)
    assert reqs[0].encode()

    # Bool inputs rejected before scaling (True * 10 == 10 would otherwise slip through)
    with pytest.raises(ValueError, match="must be a number"):
        fn(True, confirm=True)

    # Out-of-range raises (above 500.0 V)
    with pytest.raises(ValueError):
        fn(501.0, confirm=True)


@pytest.mark.parametrize(
    "fn_name,hr,good_freq",
    [
        ("set_f_ac_low_limit_trip", 65, 47.0),
        ("set_f_ac_high_limit_trip", 66, 51.5),
        ("set_f_ac_low_limit_reconnect", 73, 47.5),
        ("set_f_ac_high_limit_reconnect", 74, 52.0),
        ("set_f_ac_low_limit_grid", 81, 47.0),
        ("set_f_ac_high_limit_grid", 82, 52.0),
    ],
)
def test_grid_protection_freq_setter(fn_name, hr, good_freq):
    import importlib

    fn = getattr(importlib.import_module("givenergy_modbus.client.commands"), fn_name)

    with pytest.raises(ValueError, match="confirm=True"):
        fn(good_freq)

    reqs = fn(good_freq, confirm=True)
    assert len(reqs) == 1
    assert reqs[0].installer
    assert reqs[0].register == hr
    assert reqs[0].value == round(good_freq * 100)
    assert reqs[0].encode()

    # Bool inputs rejected before scaling
    with pytest.raises(ValueError, match="must be a number"):
        fn(True, confirm=True)

    # Out-of-range raises (above 70.0 Hz)
    with pytest.raises(ValueError):
        fn(71.0, confirm=True)


@pytest.mark.parametrize(
    "fn_name,hr",
    [
        ("set_t_ac_low_voltage_trip", 67),
        ("set_t_ac_high_voltage_trip", 68),
        ("set_t_ac_low_freq_trip", 69),
        ("set_t_ac_high_freq_trip", 70),
        ("set_t_ac_low_voltage_reconnect", 75),
        ("set_t_ac_high_voltage_reconnect", 76),
        ("set_t_ac_low_freq_reconnect", 77),
        ("set_t_ac_high_freq_reconnect", 78),
    ],
)
def test_grid_protection_time_setter(fn_name, hr):
    import importlib

    fn = getattr(importlib.import_module("givenergy_modbus.client.commands"), fn_name)

    with pytest.raises(ValueError, match="confirm=True"):
        fn(1.0)

    reqs = fn(2.5, confirm=True)
    assert len(reqs) == 1
    assert reqs[0].installer
    assert reqs[0].register == hr
    assert reqs[0].value == 250  # 2.5s × 100
    assert reqs[0].encode()

    # IEEE 754 residue absorbed: 0.28 × 100 = 27.999… (distance ≈ 3e-15) → value 28
    assert fn(0.28, confirm=True)[0].value == 28
    # Genuine sub-precision rejected: 0.281 × 100 = 28.099… (distance ≈ 0.1)
    with pytest.raises(ValueError, match="cannot be represented exactly"):
        fn(0.281, confirm=True)

    # Bool inputs rejected before scaling
    with pytest.raises(ValueError, match="must be a number"):
        fn(True, confirm=True)

    # Negative time is invalid
    with pytest.raises(ValueError):
        fn(-0.01, confirm=True)

    # Over uint16 ceiling (655.35 s max)
    with pytest.raises(ValueError):
        fn(700.0, confirm=True)


# --- PDU: installer=True but register not in INSTALLER_WRITE_REGISTERS ---


def test_installer_request_wrong_register_raises():
    """ensure_valid_state raises if installer=True but register is not in INSTALLER_WRITE_REGISTERS."""
    # HR 96 is in WRITE_SAFE_REGISTERS, not INSTALLER_WRITE_REGISTERS
    req = WriteHoldingRegisterRequest(_SINGLE_PHASE_REG, 1, installer=True)
    with pytest.raises(InvalidPduState, match="installer register set"):
        req.ensure_valid_state()


# ---------------------------------------------------------------------------
# Per-slot target SOCs (HR 242 + 3k / 272 + 3k)
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_ten_slot_slot_target_writes():
    from givenergy_modbus.model.inverter import SinglePhaseInverter
    from givenergy_modbus.model.register import HR
    from givenergy_modbus.model.register_cache import RegisterCache

    aio = SinglePhaseInverter.from_register_cache(RegisterCache({HR(0): 0x8001, HR(21): 620}))
    reqs = aio.set_charge_slot_target_soc(1, 80) + aio.set_charge_slot_target_soc(10, 90)
    reqs += aio.set_discharge_slot_target_soc(2, 20)
    assert [(r.register, r.value) for r in reqs] == [(242, 80), (269, 90), (275, 20)]
    client = _client(PlantCapabilities(device_type=Model.ALL_IN_ONE, arm_firmware_version=620))
    await client.one_shot_command(reqs, dry_run=True)  # must not raise
    for req in reqs:
        req.encode()  # Gate 2


@pytest.mark.asyncio
@pytest.mark.parametrize(("model", "dtc"), [(Model.HYBRID_3PH, 0x4004), (Model.AC_3PH, 0x6001)])
async def test_three_phase_slot_target_writes(model, dtc):
    from givenergy_modbus.model.inverter_threephase import ThreePhaseInverter
    from givenergy_modbus.model.register import HR
    from givenergy_modbus.model.register_cache import RegisterCache

    inverter = ThreePhaseInverter.from_register_cache(RegisterCache({HR(0): dtc, HR(21): 100}))
    reqs = inverter.set_discharge_slot_target_soc(3, 10)
    assert [(r.register, r.value) for r in reqs] == [(278, 10)]
    await _client(_caps(model)).one_shot_command(reqs, dry_run=True)  # must not raise
    for req in reqs:
        req.encode()


@pytest.mark.asyncio
async def test_aio_hybrid_slot_target_built_but_refused():
    """AIO-HY decodes three-phase, so the command builds; the gate refuses it (layout in question, giv_tcp#621)."""
    reqs = [WriteHoldingRegisterRequest(242, 80)]
    with pytest.raises(InvalidPduState, match=r"HR\(242\)"):
        await _client(_caps(Model.ALL_IN_ONE_HYBRID)).one_shot_command(reqs, dry_run=True)


def test_two_slot_map_has_no_slot_targets():
    from givenergy_modbus.client.commands import set_charge_slot_target_soc
    from givenergy_modbus.model.inverter import SinglePhaseInverter
    from givenergy_modbus.model.register import HR
    from givenergy_modbus.model.register_cache import RegisterCache
    from givenergy_modbus.model.slot_map import SINGLE_PHASE_SLOTS

    with pytest.raises(ValueError, match="2-slot models use HR 116"):
        set_charge_slot_target_soc(1, 80, SINGLE_PHASE_SLOTS)
    gen1 = SinglePhaseInverter.from_register_cache(RegisterCache({HR(0): 0x2001, HR(21): 449}))
    with pytest.raises(ValueError, match="not supported on HYBRID_GEN1"):
        gen1.set_charge_slot_target_soc(1, 80)


@pytest.mark.asyncio
async def test_two_slot_model_rejects_slot_target_registers():
    client = _client(PlantCapabilities(device_type=Model.HYBRID_GEN1, arm_firmware_version=449))
    with pytest.raises(InvalidPduState, match=r"HR\(242\)"):
        await client.one_shot_command([WriteHoldingRegisterRequest(242, 80)], dry_run=True)


@pytest.mark.parametrize(("idx", "soc"), [(0, 50), (11, 50), (1, -1), (1, 101), (True, 50), (1, 50.5)])
def test_slot_target_soc_bounds(idx, soc):
    from givenergy_modbus.client.commands import set_charge_slot_target_soc, set_discharge_slot_target_soc
    from givenergy_modbus.model.slot_map import EXTENDED_SLOTS

    for fn in (set_charge_slot_target_soc, set_discharge_slot_target_soc):
        with pytest.raises(ValueError):
            fn(idx, soc, EXTENDED_SLOTS)


# --- HR26 grid port max power output: installer tier, HYBRID_GEN3 only (#423) ---


def test_hr26_is_installer_tier_only():
    assert 26 in PDU_INSTALLER_WRITE_REGISTERS
    assert 26 not in PDU_WRITE_SAFE_REGISTERS


@pytest.mark.parametrize("model", [m for m in Model if m is not Model.HYBRID_GEN3] + [None])
def test_hr26_excluded_from_installer_set_outside_gen3(model):
    assert 26 not in manifest.installer_write_registers(model)


def test_hr26_gate_leaves_other_installer_registers_universal():
    for model in [*Model, None]:
        assert manifest.installer_write_registers(model) >= PDU_INSTALLER_WRITE_REGISTERS - {26}


@pytest.mark.asyncio
async def test_installer_command_admits_hr26_on_gen3():
    from givenergy_modbus.client.commands import set_grid_port_max_power_output

    client = _client(_caps(Model.HYBRID_GEN3))
    await client.installer_command(set_grid_port_max_power_output(5000, 5000), dry_run=True)


@pytest.mark.asyncio
@pytest.mark.parametrize("caps", [_caps(Model.HYBRID_GEN1), _caps(Model.HYBRID_HV_GEN3), _caps(Model.AC), None])
async def test_installer_command_rejects_hr26_off_gen3(caps):
    from givenergy_modbus.client.commands import set_grid_port_max_power_output

    client = _client(caps)
    with pytest.raises(InvalidPduState, match=r"HR\(26\)"):
        await client.installer_command(set_grid_port_max_power_output(3600, 5000), dry_run=True)


@pytest.mark.asyncio
async def test_one_shot_command_rejects_hr26_even_on_gen3():
    from givenergy_modbus.client.commands import set_grid_port_max_power_output

    client = _client(_caps(Model.HYBRID_GEN3))
    with pytest.raises(InvalidPduState):
        await client.one_shot_command(set_grid_port_max_power_output(5000, 5000), dry_run=True)


def test_hr26_uninstaller_request_rejected_at_pdu():
    with pytest.raises(InvalidPduState, match=r"HR\(26\)"):
        WriteHoldingRegisterRequest(26, 5000).ensure_valid_state()


def test_set_grid_port_max_power_output_bounds():
    from givenergy_modbus.client.commands import set_grid_port_max_power_output

    [req] = set_grid_port_max_power_output(5000, 5000)
    assert (req.register, req.value, req.installer) == (26, 5000, True)
    assert set_grid_port_max_power_output(0, 3600)[0].value == 0
    for watts, rated in [(5001, 5000), (-1, 5000), (3600, 0)]:
        with pytest.raises(ValueError):
            set_grid_port_max_power_output(watts, rated)
    for bad in [True, 3600.5, "3600"]:
        with pytest.raises(ValueError):
            set_grid_port_max_power_output(bad, 5000)  # type: ignore[arg-type]


@pytest.mark.asyncio
@pytest.mark.parametrize("caps", [_caps(Model.HYBRID_GEN1), _caps(Model.AC), None])
async def test_raw_send_rejects_hr26_off_gen3(caps):
    """The model gate also holds at the send boundary, so a raw execute() can't bypass it."""
    client = _client(caps)
    req = WriteHoldingRegisterRequest(26, 5000, installer=True)
    with pytest.raises(InvalidPduState, match=r"HR\(26\)"):
        await client.send_request_and_await_response(req, timeout=0.01, retries=0)
    with pytest.raises(InvalidPduState, match=r"HR\(26\)"):
        await client.execute([req], timeout=0.01, retries=0)


def test_model_gated_write_permitted_only_gates_listed_registers():
    assert manifest.model_gated_write_permitted(26, Model.HYBRID_GEN3)
    assert not manifest.model_gated_write_permitted(26, Model.HYBRID_GEN1)
    assert not manifest.model_gated_write_permitted(26, None)
    assert manifest.model_gated_write_permitted(308, None)
    assert manifest.model_gated_write_permitted(96, Model.HYBRID_GEN1)


@pytest.mark.asyncio
@pytest.mark.parametrize("address", [0x32, 0x33, 0x00])
async def test_raw_send_rejects_hr26_not_addressed_to_inverter(address):
    """On Gen 3, HR26 must target the inverter (0x11); 0x32+ is where battery packs sit."""
    client = _client(_caps(Model.HYBRID_GEN3))
    req = WriteHoldingRegisterRequest(26, 5000, installer=True, device_address=address)
    with pytest.raises(InvalidPduState, match=r"HR\(26\)"):
        await client.installer_command([req])
    with pytest.raises(InvalidPduState, match=r"HR\(26\)"):
        await client.execute([req], timeout=0.01, retries=0)


def test_model_gated_write_permitted_checks_address():
    assert manifest.model_gated_write_permitted(26, Model.HYBRID_GEN3, 0x11)
    assert not manifest.model_gated_write_permitted(26, Model.HYBRID_GEN3, 0x32)
    assert manifest.model_gated_write_permitted(308, Model.HYBRID_GEN1, 0x32)


@pytest.mark.asyncio
async def test_installer_dry_run_rejects_hr26_not_addressed_to_inverter():
    """The preflight catches a wrong address before any write in the batch is queued."""
    client = _client(_caps(Model.HYBRID_GEN3))
    req = WriteHoldingRegisterRequest(26, 5000, installer=True, device_address=0x32)
    with pytest.raises(InvalidPduState, match=r"0x32"):
        await client.installer_command([req], dry_run=True)


# ---------------------------------------------------------------------------
# EMS car charge boost (HR 2073)
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
@pytest.mark.parametrize("model", [Model.EMS, Model.EMS_COMMERCIAL])
async def test_ems_accepts_car_charge_boost(model):
    from givenergy_modbus.model.ems import Ems
    from givenergy_modbus.model.register_cache import RegisterCache

    reqs = Ems.from_register_cache(RegisterCache()).set_car_charge_boost(7400)
    assert [(r.register, r.value) for r in reqs] == [(2073, 7400)]
    await _client(_caps(model)).one_shot_command(reqs, dry_run=True)  # must not raise
    for req in reqs:
        req.encode()  # Gate 2 admits 2073


@pytest.mark.asyncio
@pytest.mark.parametrize("model", [Model.HYBRID_GEN1, Model.AC, Model.HYBRID_3PH, Model.GATEWAY, None])
async def test_non_ems_rejects_car_charge_boost(model):
    client = _client(_caps(model) if model is not None else None)
    with pytest.raises(InvalidPduState, match=r"HR\(2073\)"):
        await client.one_shot_command([WriteHoldingRegisterRequest(2073, 7400)], dry_run=True)


@pytest.mark.parametrize("bad", [-1, 22001, True, 2.5, "7400"])
def test_car_charge_boost_bounds(bad):
    from givenergy_modbus.client.commands import set_car_charge_boost

    with pytest.raises(ValueError):
        set_car_charge_boost(bad)


def test_car_charge_mode_not_writable():
    """HR 2072 (car charge mode) is deliberately left out of both gates; only 2073 was added."""
    assert 2072 not in manifest.WRITE_SAFE_EMS
    assert 2072 not in PDU_WRITE_SAFE_REGISTERS


def test_car_charge_boost_accepts_range_ends():
    from givenergy_modbus.client.commands import set_car_charge_boost

    assert set_car_charge_boost(0)[0].value == 0
    assert set_car_charge_boost(22000)[0].value == 22000


@pytest.mark.asyncio
@pytest.mark.parametrize("arm_fw", [13, 15, None])
async def test_gateway_without_firmware_evidence_keeps_the_two_slot_map(arm_fw):
    """Firmware other than GAAA0014 (e.g. GAAA0013, giv_tcp#723) or unknown keeps the 2-slot map (#444).

    HR(31/32) stays charge slot 2; slots 3-10 and the per-slot targets are refused.
    """
    from givenergy_modbus.model.inverter import SinglePhaseInverter
    from givenergy_modbus.model.register import HR
    from givenergy_modbus.model.register_cache import RegisterCache
    from givenergy_modbus.model.slot_map import SINGLE_PHASE_SLOTS

    if arm_fw is not None:
        gw = SinglePhaseInverter.from_register_cache(RegisterCache({HR(0): 0x7001, HR(21): arm_fw}))
        assert gw.slot_map is SINGLE_PHASE_SLOTS
    client = _client(PlantCapabilities(device_type=Model.GATEWAY, arm_firmware_version=arm_fw))
    await client.one_shot_command([WriteHoldingRegisterRequest(31, 100)], dry_run=True)  # must not raise
    for reg in (243, 248, 242):
        with pytest.raises(InvalidPduState, match=rf"HR\({reg}\)"):
            await client.one_shot_command([WriteHoldingRegisterRequest(reg, 100)], dry_run=True)
