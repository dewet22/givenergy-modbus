"""Declarative capability manifest — model(+firmware) → register semantics (#293, Slice A).

One place answering "what does this register/field mean on this model". Grown in
slices: A (this file's initial content) covers register SEMANTICS — value-source
routing and per-model field identity. Slice B added the capability fact tables
(`CAPABILITIES`, `has_extended_slots`); Slice C1 added the polling-range tables
(`LOAD_CONFIG_RANGES`, `REFRESH_IR_RANGES`, `gated_ranges`); Slice D added the
write surface (`WRITE_SAFE_*`, `write_safe_registers`); detect-time polling
remains in client.py/plant.py's already-shared helpers (C2 was investigated and
found already unified by #268).

Keys are the RESOLVED specific ``Model`` (from ``resolve_model``), never the coarse
family. Every accessor takes ``arm_fw`` so a firmware column exists in the contract
from day one; no Slice A row uses it (future users: slot_map's ``HYBRID_GEN3 and
arm_fw > 302`` extended-slot wrinkle, the Gateway V1/V2 layout variant — Slice B+).
"""

from dataclasses import dataclass

from givenergy_modbus.model.inverter import Model
from givenergy_modbus.pdu.write_registers import INSTALLER_WRITE_REGISTERS

# Per-(specific-model, metric) authoritative battery-energy source (#184; relocated
# verbatim from inverter._BATTERY_ENERGY_SOURCE in Slice A). Declared only where a
# wire capture positively confirms it; an absent model or metric routes to None
# (honest "no evidence yet" + a forcing function for which captures to chase).
# "today"/"total" each map to an altN whose register name is built as
# e_battery_{charge,discharge}_{metric}_{altN} (see SinglePhaseInverter._battery_energy).
#
#   alt1 = IR(36/37) daily, IR(180/181) total   alt2 = IR(182/183) daily, HR total (dead)
#   alt3 = HR(4113/4114) daily (dead, never polled — see #48)
#
# Evidence (tests/fixtures/captures/): GEN1 populates the alt2 daily registers as
# authoritative and IR alt1 totals; AC/AIO populate alt1 daily, totals unknown → None.
# GEN2 populates the alt1 daily registers (IR36/37) like AC/AIO — NOT GEN1's alt2 (hass#293
# capture: alt1 daily 4.7/5.5 kWh, corroborated by e_ac_charge_today ~= 4.8; alt2 daily read 0).
# GEN2 total is deferred: alt1 total (IR180/181) read an implausible 0 on that capture and the
# likely register (HR4111/4112) wasn't polled — undeclared → honest None until a fuller capture.
# GEN3 also populates the alt1 daily registers, on two units (hass#309): ARM 316 live read
# 15.0/14.2 kWh with e_ac_charge_today = 14.3; ARM 318 capture 4.3/4.1 kWh, where IR37 ticks
# up while the battery discharges and IR36 holds. IR180-183 read 0 on both, so alt2 daily is
# dead and the total stays an honest None.
VALUE_SOURCES: dict[str, dict[Model, str]] = {
    "battery_energy_today": {
        Model.HYBRID_GEN1: "alt2",
        Model.HYBRID_GEN2: "alt1",
        Model.HYBRID_GEN3: "alt1",
        Model.AC: "alt1",
        Model.ALL_IN_ONE: "alt1",
    },
    "battery_energy_total": {
        Model.HYBRID_GEN1: "alt1",
    },
}

# Firmware-gated overrides of VALUE_SOURCES: (metric, model) -> (min_arm_fw, source).
# A unit at or above min_arm_fw routes to `source` instead; a None source is an honest
# None. Evidence: the GEN1 fixtures are ARM 449 (alt2 daily, alt1 total, as above). GEN1
# ARM 451 (hass#321, two units) populates the alt1 daily registers instead (IR36 = 8.5 kWh
# charge, corroborated by e_ac_charge_today = 9.1) and reads 0 across IR180-183, so both
# the alt2 daily and alt1 total rows report 0 there. Total stays None until a capture
# confirms a lifetime source (the battery's own IR105/106 counters wrap at 6553.5 kWh).
VALUE_SOURCE_FW_OVERRIDES: dict[str, dict[Model, tuple[int, str | None]]] = {
    "battery_energy_today": {
        Model.HYBRID_GEN1: (451, "alt1"),
    },
    "battery_energy_total": {
        Model.HYBRID_GEN1: (451, None),
    },
}


def battery_energy_source(model: Model, metric: str, arm_fw: int | None = None) -> str | None:
    """Return the authoritative altN source tag for a battery-energy metric, or None.

    A ``VALUE_SOURCE_FW_OVERRIDES`` row applies when ``arm_fw`` is known and at or above
    its minimum firmware; otherwise the model's ``VALUE_SOURCES`` row is used.
    """
    key = f"battery_energy_{metric}"
    override = VALUE_SOURCE_FW_OVERRIDES.get(key, {}).get(model)
    if override is not None and arm_fw is not None and arm_fw >= override[0]:
        return override[1]
    return VALUE_SOURCES.get(key, {}).get(model)


# IR(44)/IR(45-46) identity overrides (#293): on these models the registers carry the
# inverter's battery-discharge AC OUTPUT, not PV generation — delta-evidenced against
# HV-stack counters (AberDino's 2×AIO, 2026-07-02: IR44 = 0.90× stack discharge,
# accumulates pre-dawn, flat through an 11.5 kWh PV midday) and the ems_2_inv_3_bat_a
# fixture's Model.AC units (IR44 == battery discharge). Unlisted models keep the
# status quo (e_pv_generation_* live — the #174 hybrid verdict); adding a row here is
# the entire upgrade path when new evidence lands. AIO_COMMERCIAL/ALL_IN_ONE_HYBRID
# are ThreePhase-decoded and never reach the SinglePhaseInverter validator.
FIELD_IDENTITY: dict[str, frozenset[Model]] = {
    "ir44_inverter_out": frozenset({Model.AC, Model.ALL_IN_ONE}),
    # DC hybrids where IR44 is total inverter AC output: PV plus battery discharge, less
    # battery charge from PV. A HYBRID_GEN3 (ARM 316) read IR44 = 18.7 kWh against 7.7 kWh
    # from its PV strings (IR17 + IR19), with 14.2 kWh discharged. Unlike the row above this
    # doesn't move the value: e_consumption_today needs the AC output figure. It only keeps
    # e_pv_direct_today off. The committed GEN2 capture shows the same pattern (28.6 against
    # 24.5 kWh), but GEN1/GEN2 already publish that field, so they are left alone here.
    "ir44_includes_battery_output": frozenset({Model.HYBRID_GEN3}),
    # Models where PV is metered on the AC side, so IR(1)/IR(2) and IR(8)/IR(9) do not
    # describe a DC string even though the power/energy members of the family do carry
    # real generation figures (hass#281).
    #
    # Evidence, strongest first. On the AIO (`aio_a` fw612 capture) `v_pv1` is
    # bit-identical to `v_ac1` in all 49 states, tracking it across nine distinct
    # voltages, while `i_pv1` takes only two values against 24 distinct `p_pv1` values —
    # so neither reading is a coherent string measurement, and `p_pv1 != v_pv1 * i_pv1`.
    # On DC hybrids the same product reconciles with `p_pv1` (GEN1, GEN2, HYBRID_HV_GEN3)
    # and `v_pv1` sits 43-142 V clear of mains, so those keep the fields.
    #
    # Model.AC is listed on the structural argument rather than corpus evidence: an
    # AC-coupled unit has no DC string for these registers to describe. Every AC capture
    # we hold reads `p_pv1 == 0`, so none of them can corroborate it directly; the one
    # live sample (a GIV-AC3.0 on hass#281) has v_pv1 within ~1.6 V of mains rather than
    # exactly equal, which is weaker than the AIO signature.
    #
    # AC_3PH is deliberately absent despite being is_ac_coupled. This row is applied by
    # SinglePhaseInverter._apply_field_identity, and ThreePhaseInverter carries no model
    # validators at all, so listing AC_3PH would read as handled while doing nothing.
    # Extending the routing to three-phase is its own piece of work.
    "pv_string_vi_ac_derived": frozenset({Model.AC, Model.ALL_IN_ONE}),
}


def ir44_includes_battery_output(model: Model, arm_fw: int | None = None) -> bool:
    """True when IR44 is known not to stand in for PV generation on this DC hybrid (hass#309)."""
    return model in FIELD_IDENTITY["ir44_includes_battery_output"]


def ir44_is_inverter_output(model: Model, arm_fw: int | None = None) -> bool:
    """True when IR44/IR45-46 carry inverter output (not PV) on this model (#293)."""
    return model in FIELD_IDENTITY["ir44_inverter_out"]


def pv_string_vi_is_ac_derived(model: Model, arm_fw: int | None = None) -> bool:
    """True when v_pv*/i_pv* are AC-side artefacts rather than string readings (hass#281)."""
    return model in FIELD_IDENTITY["pv_string_vi_ac_derived"]


# Consumption-family evidence gate (#293): a candidate corrected-AIO consumption
# formula — pv_day + grid_import − grid_export + battery_discharge − battery_charge —
# was checked against the AberDino 2×AIO site (2026-06-29/30 delta analysis). On
# 2026-06-30 it yields 33.7 kWh, far outside the only same-site load reference (the
# Gateway rollup's e_load_today, 8.1-18.7 kWh/day) — but that reference is from OTHER
# days, so there is no same-day pair to validate the formula's tolerance against.
# Gate: FAIL. inverter.py's consumption-family deriveds (e_consumption_today,
# e_self_consumption_today/_total, e_pv_direct_today) therefore stay None on AC/AIO —
# not via a dedicated guard, but because the IR44 identity routing above already
# makes e_pv_generation_today/_total None there, and each derived's own
# None-propagation does the rest. No FIELD_IDENTITY/VALUE_SOURCES row exists for the
# repair itself because there is nothing to route yet: the gate failed, so there is no
# formula to enable. Missing evidence to close this: a same-day Gateway e_load_today +
# AIO grid/battery/PV counters snapshot — a targeted ask goes to the reporter via hass
# post-merge.
#
# Adjacent evidence, NOT sufficient to flip the gate: tests/fixtures/captures/
# gateway_2aio_a (same AberDino site, 2026-07-03) carries the Gateway's own rollup
# (IR1640-1798) — e_pv_today/e_grid_import_today/e_grid_export_today/e_aio_charge_
# today/e_aio_discharge_today alongside the Gateway's own independently-metered
# e_load_today, all from the same register poll. The candidate formula computed from
# that rollup closes within ~0.1 kWh of e_load_today in BOTH committed captures
# (daylight: 7.8 vs 7.7; night: 18.6 vs 18.7) — the formula's physics look sound at
# this site. But it validates the Gateway's own CT-metered aggregates, not the
# standalone AIO's local IR44-based e_pv_generation_today (independently confirmed
# contaminated by #293) that SinglePhaseInverter.e_consumption_today would consume for
# a directly-polled, non-gateway-fronted AIO — this capture has no per-AIO register
# bank to cross-check against. Whether that distinction matters (and whether a
# gateway-fronted plant even needs the repair, since GatewayV1 already exposes
# e_load_today natively) is a maintainer call, not resolved here.

# Per-model capability facts, one frozenset per named fact. Relocated from six
# independently-defined module constants (#293 Slice B): plant.py's _HV_MODELS,
# _THREE_PHASE_MODELS, _AC_CONFIG_BLOCK_MODELS, _SMART_LOAD_CAPABLE_MODELS,
# _HV_CABINET_MODELS, _PEAK_SHAVING_MODELS, and inverter.py's AC_COUPLED_MODELS.
# _THREE_PHASE_MODELS was independently duplicated in inverter_threephase.py under
# the public name THREE_PHASE_MODELS — same membership, two copies, nothing stopped
# them drifting apart. Both public names (AC_COUPLED_MODELS, THREE_PHASE_MODELS) are
# kept as deprecated __getattr__ shims in their original modules.
CAPABILITIES: dict[str, frozenset[Model]] = {
    # Models whose battery architecture is HV (BCU/BMU stacks rather than LV packs).
    "is_hv": frozenset(
        {
            Model.HYBRID_3PH,
            Model.AC_3PH,
            Model.ALL_IN_ONE,
            Model.HYBRID_HV_GEN3,
            Model.ALL_IN_ONE_HYBRID,
        }
    ),
    # Models with registers in the 1000-range (HR 1000-1124, IR 1000-1413), i.e.
    # genuinely three-phase units that expose the per-phase bank. The residential
    # ALL_IN_ONE (DTC family "8") is HV but SINGLE-phase — it error-responds to
    # 1000-range reads and decodes via the single-phase IR(0)/IR(180) banks instead.
    # Verified against real AIO hardware and the GE spec sheet (3.6 kW/16 A). See #105.
    #
    # HYBRID_HV_GEN3 (DTC family "81") is the same shape — a residential HV hybrid on a
    # single phase — and was swept in with the HV family until the first 81xx capture
    # (hass#295, a GIV-HY-8.0-G3-HV) contradicted it. Note it does NOT error-respond to
    # the 1000-range: it answers every read with zeros, so the misclassification
    # presented as a live-but-idle plant (SOC 0 %, both PV strings 0 W) rather than an
    # obvious decode failure. Readability is therefore not a usable discriminator here.
    "is_three_phase": frozenset(
        {
            Model.HYBRID_3PH,
            Model.AC_3PH,
            Model.AIO_COMMERCIAL,
            Model.ALL_IN_ONE_HYBRID,
        }
    ),
    # Three-phase models whose firmware leaves the single-phase IR(0-239) block all zero, so
    # inherited fields there are routed to native registers or reported None (hass#328).
    # Wire-proven on two HYBRID_3PH units (GIV-3HY-11). AC_3PH, AIO_COMMERCIAL and
    # ALL_IN_ONE_HYBRID stay out until a capture shows the same (the hass#329 unit classified
    # ALL_IN_ONE_HYBRID does populate IR(0-59)). Known gap: HYBRID_3PH also covers DTC 0x4007
    # (GIV-PM-30/50 power module), unproven; the evidence is the 3HY family (0x4004).
    "single_phase_ir_block_unpopulated": frozenset({Model.HYBRID_3PH}),
    # AC-coupled inverters — no integrated DC battery.
    "is_ac_coupled": frozenset({Model.AC, Model.AC_3PH}),
    # Models that expose the HR(300-359) AC-output config block: export_priority
    # (HR311), battery_*_limit_ac (HR313/314), enable_eps (HR317), pause mode/slot
    # (HR318-320). Present on AC-coupled inverters AND the All-in-One. HYBRID_GEN1
    # times out when polled for it (#162); HYBRID_GEN3 answers, and is polled via
    # polls_hr300_for_pause below instead.
    # NB: strictly a register-surface fact — block presence does NOT imply the AC pair
    # (HR313/314) replaces the DC battery-rate controls (HR111/112). On the AIO the DC
    # pair remains the operative battery-rate control (field-verified on a Gen-1 AIO:
    # both GivTCP and the official app write HR111, hass#281). Scope control routing on
    # is_ac_coupled instead; see also the consumer note on #302.
    "has_ac_config_block": frozenset({Model.AC, Model.AC_3PH, Model.ALL_IN_ONE}),
    # DC hybrids that DO answer the HR(300-359) block, polled for the battery pause
    # registers (HR318-320). Firmware-gated below: verified on one HYBRID_GEN3 (ARM fw
    # 316, #446) and one HYBRID_GEN2 (ARM fw 920, hass#293). A read capability only: pause writes are gated by
    # battery_pause_write_registers(). Separate from has_ac_config_block so a DC hybrid
    # doesn't gain writes to the AC-output controls (HR311/313/314/317), unverified there.
    "polls_hr300_for_pause": frozenset({Model.HYBRID_GEN2, Model.HYBRID_GEN3}),
    # Gateways whose charge/discharge rate (HR313/314) is read via HR(300,60) and writable
    # (#373/#427). Firmware-gated (_GATEWAY_RATE_FIRMWARE): it gates the read and the writes
    # together. Not has_ac_config_block, which would also admit HR311/317 without evidence.
    "has_gateway_rate_registers": frozenset({Model.GATEWAY}),
    # Models with a *readable* Smart Load slot block at HR(540-599). Deliberately
    # empty — no model has been confirmed to return data on real hardware; HYBRID_GEN1
    # is confirmed to time out on the read (#179). Gate off until a capture confirms.
    #
    # The gate's eventual SHAPE is now better constrained, even though the set stays
    # empty. The working theory was a monotonic ARM-firmware floor, anchored by that
    # GEN1 at fw 449. A second non-supporting sample — a HYBRID_GEN2 at fw 920, well
    # above 449 (hass#293) — does not fit a firmware-only gate, so this looks
    # model-scoped, or model-and-firmware. Still no SUPPORTING sample from anyone, so
    # the upper bracket remains unknown; don't re-derive the firmware-floor theory.
    "has_smart_load_block": frozenset(),
    # Models with a readable HV cabinet topology block at HR(499-510). Deliberately
    # empty — no model confirmed on real hardware yet (#265).
    "has_hv_cabinet_block": frozenset(),
    # Models with a readable peak-shaving block at HR(20000-20051). Deliberately
    # empty — no model confirmed on real hardware yet.
    "has_peak_shaving_block": frozenset(),
    # EMS models — energy management systems.
    "is_ems": frozenset({Model.EMS, Model.EMS_COMMERCIAL}),
    # Gateway models.
    "is_gateway": frozenset({Model.GATEWAY}),
    # Models with per-slot target SOCs on the 10-slot block (HR 242 + 3k charge, HR 272 + 3k
    # discharge; the GE app's "AC Charge n Upper SOC % Limit" / "DC Discharge n Lower SOC %
    # Limit"): single-phase 10-slot models, and HYBRID_3PH / AC_3PH, where the async fork wrote
    # them at the same addresses. HYBRID_GEN3 only above ARM fw 302, where it uses the 10-slot
    # map (firmware gate below). Evidence: AIO captures at ARM 612/620 read plausible values
    # (hass#319), and GivTCP writes all of these in the field through britkat1980's fork (#440).
    # GATEWAY on the firmware where it is 10-slot (GAAA0014 captures read the targets in the
    # documented layout, #444). Not ALL_IN_ONE_HYBRID / AIO_COMMERCIAL, whose layout is in
    # question (giv_tcp#621).
    "has_slot_target_soc": frozenset(
        {
            Model.ALL_IN_ONE,
            Model.HYBRID_GEN4,
            Model.HYBRID_HV_GEN3,
            Model.HYBRID_GEN3,
            Model.HYBRID_3PH,
            Model.AC_3PH,
            Model.GATEWAY,
        }
    ),
}


# ARM firmware range on which HYBRID_GEN3 battery pause is trusted, for both the read
# (polls_hr300_for_pause) and the writes (battery_pause_write_registers()). Evidence is one
# unit on fw 316 (#446), so exactly 316. Widening admits writes as well as the poll, so
# widen only when an owner on another version confirms that HR(300,60) answers (if it
# doesn't, every load_config() fails, #162), that pause mode takes effect, and that the
# slot registers read back after a write.
_HYBRID_GEN3_PAUSE_FIRMWARE = range(316, 317)

# ARM firmware on which HYBRID_GEN2 is trusted to answer HR(300,60), for the read only. One
# unit on fw 920 answered with real data (rated power 3600 W at HR308, a 05:30-07:29 pause
# slot at HR319/320; hass#293). Pause writes on GEN2 don't depend on this: see
# _BATTERY_PAUSE_WRITE_GATES. Widen when another version is confirmed to answer the bank.
_HYBRID_GEN2_HR300_FIRMWARE = range(920, 921)

# ARM firmware on which the Gateway's rate pair is trusted, for the HR(300,60) read and the
# HR313/314 writes. Evidence is GAAA0014 (HR21 = 14): every HR(300,60) read in the
# gateway_gaaa0014 captures and GivTCP's shared Gateway capture succeeds (313/314 = 50/100),
# and a GivTCP write at 0x11 read back (#373/#427). GAAA0013 is deployed (giv_tcp#723) with no
# evidence either way. Widen when another version is confirmed to answer the bank and accept
# the writes.
_GATEWAY_RATE_FIRMWARE = range(14, 15)

# Capabilities that also need a known ARM firmware in range, per model; all others depend
# on the model alone. Within a gated capability a None row is model-level, and a model in
# the capability's set but missing its row here fails closed. Polling a bank the inverter
# doesn't answer fails every load_config().
_CAPABILITY_FIRMWARE_GATES: dict[str, dict[Model, range | None]] = {
    "polls_hr300_for_pause": {
        Model.HYBRID_GEN2: _HYBRID_GEN2_HR300_FIRMWARE,
        Model.HYBRID_GEN3: _HYBRID_GEN3_PAUSE_FIRMWARE,
    },
    "has_gateway_rate_registers": {Model.GATEWAY: _GATEWAY_RATE_FIRMWARE},
    # None = model-level. Gen 3 has the 10-slot block only above fw 302 (has_extended_slots).
    "has_slot_target_soc": {
        Model.ALL_IN_ONE: None,
        Model.HYBRID_GEN4: None,
        Model.HYBRID_HV_GEN3: None,
        Model.HYBRID_GEN3: range(303, 1 << 16),
        Model.HYBRID_3PH: None,
        Model.AC_3PH: None,
        # Follows the Gateway's 10-slot gate (GAAA0014, whose captures read the targets).
        Model.GATEWAY: _GATEWAY_RATE_FIRMWARE,
    },
}


def has_capability(name: str, model: Model | None, arm_fw: int | None = None) -> bool:
    """Return True if `model` has the named capability fact.

    `model` accepts `None` because callers pass `self.model`, which is `None` when
    the device type code hasn't been read yet — `None in CAPABILITIES[name]` is a
    safe, honest `False` rather than forcing every call site to guard first.
    `name` must be a key in `CAPABILITIES` — an unknown name raises `KeyError` rather
    than silently returning False, since every call site is our own static-string
    code and a typo should fail loudly. `arm_fw` matters only for the facts in
    `_CAPABILITY_FIRMWARE_GATES`, where unknown firmware (`None`) returns False.
    """
    if model not in CAPABILITIES[name]:
        return False
    gates = _CAPABILITY_FIRMWARE_GATES.get(name)
    if gates is None:
        return True
    if model not in gates:
        return False
    fw_range = gates[model]  # type: ignore[index]  # model is not None here
    return fw_range is None or (arm_fw is not None and arm_fw in fw_range)


# Models using the extended 10-slot map (HR 240-299 for slots 3-10). Relocated from
# plant.py's _EXTENDED_SLOT_MODELS (#293 Slice B) — that copy listed HYBRID_GEN3
# unconditionally, which disagreed with the register-layout decision actually made by
# SinglePhaseInverter.slot_map (inverter.py), which only treats HYBRID_GEN3 as
# extended above firmware 302. slot_map.py's own EXTENDED_SLOTS comment already
# stated the correct rule; this fixes plant.py's copy to match it. ALL_IN_ONE_HYBRID
# is three-phase-decoded and always uses THREE_PHASE_SLOTS (never the literal
# EXTENDED_SLOTS object) — but THREE_PHASE_SLOTS genuinely has 10 slot pairs too, so
# it belongs in this CAPABILITY set regardless of which SlotMap object serves it.
# GATEWAY: GivEnergy's register map (v4.1.6, "Ten stage charge and discharge time control",
# HR 240-479) lists the 10-slot block on every model except AC 3.0 and Gen 1/2, and the
# Gateway answers HR(240,60) in every gateway_gaaa0014 capture and GivTCP's shared Gateway
# capture, in the documented layout (charge targets 100, discharge targets 4). GivTCP runs
# Gateways on this map (#577). No Gateway slot write has been captured yet. Firmware-gated
# to GAAA0014 (HR21 = 14), as its rate pair is: the captures are all that version, and
# GAAA0013 is deployed (giv_tcp#723) with no evidence either way, so other firmware keeps the
# 2-slot map it had (and the HR(240,60) read stays off) until an owner confirms the block.
_EXTENDED_SLOT_MODELS: frozenset[Model] = frozenset(
    {Model.HYBRID_GEN4, Model.ALL_IN_ONE, Model.ALL_IN_ONE_HYBRID, Model.HYBRID_HV_GEN3}
)
_EXTENDED_SLOT_FIRMWARE_GATE: dict[Model, range] = {
    Model.HYBRID_GEN3: range(303, 1 << 16),
    Model.GATEWAY: _GATEWAY_RATE_FIRMWARE,  # GAAA0014 only, the same evidence as its rate pair
}


def has_extended_slots(model: Model, arm_fw: int | None = None) -> bool:
    """True if `model` (at this firmware) uses the extended 10-slot map (HR 240-299)."""
    if model in _EXTENDED_SLOT_MODELS:
        return True
    fw_range = _EXTENDED_SLOT_FIRMWARE_GATE.get(model)
    return fw_range is not None and arm_fw is not None and arm_fw in fw_range


@dataclass(frozen=True)
class RegisterRange:
    """A register range to poll: type, base address, and count (#293 Slice C1)."""

    reg_type: str  # "HR" | "IR"
    base_register: int
    register_count: int


# HR(1000-1124) — three-phase config block. Kept as a standalone constant (not a
# LOAD_CONFIG_RANGES entry) because load_config()'s original code checks
# is_three_phase BEFORE has_extended_slots BEFORE the tail facts below, and
# ALL_IN_ONE_HYBRID can have both is_three_phase and has_extended_slots true
# simultaneously — the relative order matters and must stay exactly as it was
# (#293 Slice C1). HYBRID_HV_GEN3 also held both until hass#295 reclassified it
# single-phase, leaving ALL_IN_ONE_HYBRID as the sole model exercising the ordering.
LOAD_CONFIG_THREE_PHASE_RANGES: list[RegisterRange] = [
    RegisterRange("HR", 1000, 60),
    RegisterRange("HR", 1060, 60),
    RegisterRange("HR", 1120, 5),
]

# The load_config() facts with no interleaving among themselves or with
# is_three_phase/has_extended_slots in the original code — safe to drive off one
# generic table+loop in this exact insertion order (#293 Slice C1).
LOAD_CONFIG_RANGES: dict[str, list[RegisterRange]] = {
    # HR(540-599) — Smart Load scheduling slots 1–10 (HR554-573). Gated because the
    # block was added from the app's Direct Control catalogue (writable surface only
    # — never confirmed to answer a live read) and HYBRID_GEN1 times out on it (#179).
    # The gate set is currently empty, so this is off for every model pending
    # hardware confirmation. Unmodelled registers in 540-553 and 574-599 are
    # silently ignored by Plant.update(). (#48, #179)
    "has_smart_load_block": [RegisterRange("HR", 540, 60)],
    # HR(499-510) — HV cabinet topology (12 registers: counts, ratings). Gated
    # because the block is from the GivEnergy app v4.0.7 and no model has been
    # confirmed to answer a live read. The gate set is empty until a capture
    # confirms the block responds. (#265)
    "has_hv_cabinet_block": [RegisterRange("HR", 499, 12)],
    # HR(20000-20051) — peak-shaving / valley-filling (sparse: 20000-20003,
    # 20020-20021, 20050-20051). Gated because the block is from the GivEnergy app
    # v4.0.7 and no model has been confirmed to answer a live read. The 52-register
    # window covers all defined offsets; undefined registers in the middle are
    # silently ignored by Plant.update().
    "has_peak_shaving_block": [RegisterRange("HR", 20000, 52)],
    # HR(300-359) — AC-output config: export_priority (HR311), battery_*_limit_ac
    # (HR313/314), enable_eps (HR317), pause mode/slot (HR318-320). Present on
    # AC-coupled inverters AND the All-in-One; HYBRID_GEN1 times out on this block
    # (#162). Confirmed present on Model.AC (hass#52 portal writes) and
    # the AIO (live poll populated these fields, #105).
    "has_ac_config_block": [RegisterRange("HR", 300, 60)],
    # Same HR(300-359) bank, for HYBRID_GEN3 battery pause (firmware-gated). Disjoint
    # from has_ac_config_block's model set, so the bank is never requested twice.
    "polls_hr300_for_pause": [RegisterRange("HR", 300, 60)],
    "is_ems": [RegisterRange("HR", 2040, 36)],
    # The Gateway's charge/discharge rate, HR313/314 (#373/#427), on the firmware confirmed to
    # answer the bank (see _GATEWAY_RATE_FIRMWARE). Disjoint from the other HR(300,60) owners.
    "has_gateway_rate_registers": [RegisterRange("HR", 300, 60)],
}

# _refresh_banks()'s three capability-gated IR ranges — no interleaving among
# themselves in the original code, safe to drive off one generic table+loop
# (#293 Slice C1).
REFRESH_IR_RANGES: dict[str, list[RegisterRange]] = {
    "is_three_phase": [RegisterRange("IR", b, min(60, 1414 - b)) for b in range(1000, 1414, 60)],
    # IR(0,60): the EMS's plant energy counters (britkat1980/giv_tcp#637) — the cloud reads this
    # bank from the EMS, so it answers; previously only seen as relayed replies. IR(2040,55):
    # the EMS page.
    "is_ems": [RegisterRange("IR", 0, 60), RegisterRange("IR", 2040, 55)],
    "is_gateway": [RegisterRange("IR", b, min(60, 1860 - b)) for b in range(1600, 1860, 60)],
}


def gated_ranges(
    table: dict[str, list[RegisterRange]], model: Model | None, arm_fw: int | None = None
) -> list[RegisterRange]:
    """Every RegisterRange in `table` whose capability gate is true for `model`."""
    return [r for name, entries in table.items() if has_capability(name, model, arm_fw) for r in entries]


# ---------------------------------------------------------------------------
# Write surface (#293 Slice D): which registers each model accepts at the normal
# (non-installer) write tier. Relocated from client/commands.py's mixin ClassVars
# (_InverterCommands/_ThreePhaseCommands/_EmsCommands.WRITE_SAFE_REGISTERS) and the
# module-level _AC_CONFIG_WRITE_SAFE_REGISTERS. These are Gate 1 of the two-gate
# write-safety model — the model/capability-aware gate; Gate 2 (the universal
# pdu.write_registers supersets) and the confirm=True destructive gate are
# deliberately NOT here (danger classifications true on every model are not
# per-model capability facts). Register names in comments mirror
# client.commands.RegisterMap (not imported — commands.py sits inside the
# manifest→inverter→commands import cycle, so names live in comments).

# Universally-applicable single-phase subset — registers every single-phase inverter
# accepts. Excludes 311/313/314/317 (HR300-359 AC-config block, not verified on DC hybrids —
# gated via WRITE_SAFE_AC_CONFIG below, #295/#296/#297), 318-320 (pause mode/slot,
# model- and firmware-gated via battery_pause_write_registers() below), the 1000-range
# (three-phase) and 2040+ (EMS) registers.
WRITE_SAFE_SINGLE_PHASE: frozenset[int] = frozenset(
    {
        20,  # ENABLE_CHARGE_TARGET
        27,  # BATTERY_POWER_MODE
        29,  # SOC_FORCE_ADJUST
        *(31, 32),  # CHARGE_SLOT_2 (start, end)
        *range(35, 41),  # SYSTEM_TIME_YEAR/MONTH/DAY/HOUR/MINUTE/SECOND (35-40)
        *(44, 45),  # DISCHARGE_SLOT_2 (start, end)
        50,  # ACTIVE_POWER_RATE
        *(56, 57),  # DISCHARGE_SLOT_1 (start, end)
        59,  # ENABLE_DISCHARGE
        *(94, 95),  # CHARGE_SLOT_1 (start, end)
        96,  # ENABLE_CHARGE
        110,  # BATTERY_SOC_RESERVE
        111,  # BATTERY_CHARGE_LIMIT
        112,  # BATTERY_DISCHARGE_LIMIT
        114,  # BATTERY_DISCHARGE_MIN_POWER_RESERVE
        116,  # CHARGE_TARGET_SOC
        163,  # REBOOT
        166,  # ENABLE_RTC
        *(b + o for b in range(246, 269, 3) for o in (0, 1)),  # CHARGE_SLOT_3..10 (start/end pairs at 246+3k)
        *(b + o for b in range(276, 299, 3) for o in (0, 1)),  # DISCHARGE_SLOT_3..10 (start/end pairs at 276+3k)
    }
)

# Three-phase allowlist — DERIVED from the single-phase set (never re-typed): the
# single-phase slot pairs and scalars are swapped for their 1000-range equivalents.
WRITE_SAFE_THREE_PHASE: frozenset[int] = frozenset(
    (
        WRITE_SAFE_SINGLE_PHASE
        - {94, 95}  # CHARGE_SLOT_1_START/_END → 1113/1114
        - {31, 32}  # CHARGE_SLOT_2_START/_END → 1115/1116
        - {56, 57}  # DISCHARGE_SLOT_1_START/_END → 1118/1119
        - {44, 45}  # DISCHARGE_SLOT_2_START/_END → 1120/1121
        - {96}  # ENABLE_CHARGE → AC_CHARGE_ENABLE (1112)
        - {110}  # BATTERY_SOC_RESERVE → BATTERY_SOC_RESERVE_3PH (1109)
        - {116}  # CHARGE_TARGET_SOC → CHARGE_TARGET_SOC_3PH (1111)
    )
    | frozenset(
        {
            1078,  # BATTERY_RESERVE_SOC (three-phase only; no single-phase equivalent)
            1109,  # BATTERY_SOC_RESERVE_3PH (shadows HR 110)
            1111,  # CHARGE_TARGET_SOC_3PH (shadows HR 116)
            1112,  # AC_CHARGE_ENABLE (replaces ENABLE_CHARGE, HR 96)
            *range(1113, 1117),  # charge slots 1-2 (three-phase; start/end pairs 1113/1114, 1115/1116)
            *range(1118, 1122),  # discharge slots 1-2 (three-phase; start/end pairs 1118/1119, 1120/1121)
            1122,  # FORCE_DISCHARGE_ENABLE
            1123,  # FORCE_CHARGE_ENABLE
        }
    )
)

# EMS plant-controller allowlist — the EMS is a peer device, not an inverter subclass;
# its set does not derive from the single-phase base. Slot start/end pairs mirror
# model/slot_map.EMS_SLOTS; scalar names mirror RegisterMap.
WRITE_SAFE_EMS: frozenset[int] = frozenset(
    {
        2040,  # EMS_PLANT_ENABLE
        # EMS scheduling block (layout mirrors slot_map.EMS_SLOTS + RegisterMap scalars):
        #   2044-2052 — discharge slots 1-3, each a (start, end, EMS_DISCHARGE_TARGET_SOC_n) triple
        #   2053-2061 — charge slots 1-3, each a (start, end, EMS_CHARGE_TARGET_SOC_n) triple
        #   2062-2070 — export slots 1-3, each a (EXPORT_SLOT_n_START, _END, EMS_EXPORT_TARGET_SOC_n) triple
        #   2071 — EMS_EXPORT_POWER_LIMIT
        *range(2044, 2072),
        2073,  # EMS_CAR_CHARGE_BOOST (app "EV Charger Fast Charge Amount"; async fork + GivTCP write it)
    }
)


# HR(300-359) AC-output config-block writes, gated on has_ac_config_block rather than
# the model class: only Model.AC / All-in-One accept them — never a DC-coupled hybrid
# (HYBRID_GEN3 answers the block, but these are unverified there), a three-phase unit (it remaps these controls to
# HR1110/1108), or an undetected client (#295/#296 review). 311/317 were previously in
# the universal set, accepted on DC hybrids and undetected (#297 moved them here).
WRITE_SAFE_AC_CONFIG: frozenset[int] = frozenset(
    {
        311,  # EXPORT_PRIORITY
        313,  # BATTERY_CHARGE_LIMIT_AC
        314,  # BATTERY_DISCHARGE_LIMIT_AC
        317,  # ENABLE_EPS
    }
)


# Battery pause writes — the first firmware-gated write capability. Kept out of
# WRITE_SAFE_AC_CONFIG on purpose: the AC accepts pause mode but has no pause slot, and
# the Gen 1 hybrid accepts pause mode without having the HR(300-359) block at all, so
# block membership doesn't describe who can write these.
WRITE_SAFE_BATTERY_PAUSE_MODE: frozenset[int] = frozenset({318})  # BATTERY_PAUSE_MODE
WRITE_SAFE_BATTERY_PAUSE_SLOT: frozenset[int] = frozenset({319, 320})  # BATTERY_PAUSE_SLOT_START/_END

# model → (ARM firmware range, or None if not firmware-gated; registers granted). Only
# evidence-backed rows: a model or register missing here stays rejected until a capture
# or user log confirms it. Three-phase and EMS have no pause functions.
#   ALL_IN_ONE  — pause mode + slot sit in its HR(300-359) block (read on a live AIO,
#                 #105); write evidence is GivTCP field use, not a library capture.
#   AC          — pause mode from ARM fw 200 (user-confirmed via GivTCP); no pause slot.
#   HYBRID_GEN1 — pause mode from ARM fw 187, the real-time-control release (two units
#                 writing it successfully, britkat1980/giv_tcp#441). Slot unconfirmed.
#                 Capped below 500: resolve_model() files every "20" hybrid whose fw
#                 century isn't 3/8/9 under GEN1, so an open-ended floor would also grant
#                 318 to unknown or future lineages. Known Gen 1 lines are 1xx/2xx/4xx.
#   HYBRID_GEN3 — on one unit on ARM fw 316: PAUSE_DISCHARGE stopped the battery and
#                 DISABLED resumed it, and a changed slot read back (#446). Firmware gate
#                 shared with the read, see _HYBRID_GEN3_PAUSE_FIRMWARE.
#   HYBRID_GEN2 — pause mode + slot. GivTCP writes all three on Gen 2 with no firmware
#                 gate, as its 3.5 release did, and owners use pause mode there
#                 (britkat1980/giv_tcp#719); a Gen 2 on ARM fw 920 reads back a real slot
#                 window (hass#293). No library capture of a write yet. Not firmware-gated:
#                 the read is gated separately (_HYBRID_GEN2_HR300_FIRMWARE), so other
#                 firmware can write pause without polling it back.
_BATTERY_PAUSE_WRITE_GATES: dict[Model, tuple[range | None, frozenset[int]]] = {
    Model.ALL_IN_ONE: (None, WRITE_SAFE_BATTERY_PAUSE_MODE | WRITE_SAFE_BATTERY_PAUSE_SLOT),
    Model.AC: (range(200, 1 << 16), WRITE_SAFE_BATTERY_PAUSE_MODE),
    Model.HYBRID_GEN1: (range(187, 500), WRITE_SAFE_BATTERY_PAUSE_MODE),
    Model.HYBRID_GEN2: (None, WRITE_SAFE_BATTERY_PAUSE_MODE | WRITE_SAFE_BATTERY_PAUSE_SLOT),
    Model.HYBRID_GEN3: (_HYBRID_GEN3_PAUSE_FIRMWARE, WRITE_SAFE_BATTERY_PAUSE_MODE | WRITE_SAFE_BATTERY_PAUSE_SLOT),
}


def battery_pause_write_registers(model: Model | None, arm_fw: int | None = None) -> frozenset[int]:
    """The battery pause registers (HR 318-320) this model/firmware may write.

    Fails closed: an unknown model, or a firmware-gated model whose ARM firmware is
    unknown (``None``, e.g. capabilities restored from a payload that predates the
    field) or outside the gated range, gets the empty set.
    """
    if model is None or model not in _BATTERY_PAUSE_WRITE_GATES:
        return frozenset()
    fw_range, registers = _BATTERY_PAUSE_WRITE_GATES[model]
    if fw_range is not None and (arm_fw is None or arm_fw not in fw_range):
        return frozenset()
    return registers


# Charge slot 2 on the 10-slot map (EXTENDED_SLOTS, model/slot_map.py) is HR(243/244), and the
# legacy HR(31/32) pair isn't slot 2 there (it errors on write, giv_tcp#619, and reads 1/0 on the
# All-in-One captures). On single-phase has_extended_slots models the pair is swapped; three-phase
# models address slot 2 at HR(1115/1116) and are unaffected.
WRITE_SAFE_EXTENDED_CHARGE_SLOT_2: frozenset[int] = frozenset({243, 244})
_LEGACY_CHARGE_SLOT_2: frozenset[int] = frozenset({31, 32})

# Per-slot target SOCs of the 10-slot block (HR 242 + 3k charge, HR 272 + 3k discharge; see
# model/slot_map.py). Admitted on the has_slot_target_soc models.
WRITE_SAFE_SLOT_TARGETS: frozenset[int] = frozenset({*range(242, 270, 3), *range(272, 300, 3)})

# Three-phase charge/discharge power rate (HR 1110 / 1108, the three-phase homes of HR 313/314).
# Model-scoped, not in WRITE_SAFE_THREE_PHASE: the evidence (the async fork's TPH_*_LIMIT_AC and
# GivTCP's writer) covers only the "3ph" models. GivTCP sends the All in One-HY to HR 313/314
# (giv_tcp#630/#645; it rejects 1000-range reads, giv_tcp#621) and refuses AIO_COMMERCIAL.
WRITE_SAFE_THREE_PHASE_AC_LIMITS: frozenset[int] = frozenset({1108, 1110})
_THREE_PHASE_AC_LIMIT_MODELS: frozenset[Model] = frozenset({Model.HYBRID_3PH, Model.AC_3PH})

# Gateway charge/discharge rate pair. The Gateway controls the All-in-Ones behind it through an
# inverter-shaped HR bank at 0x11, and consumers write it through plant.inverter (a
# SinglePhaseInverter for Model.GATEWAY) — GivTCP and the async fork have always sent Gateway
# writes as plain single-phase HR writes, so its base set is the single-phase one. On top of
# that, HR313/314 on has_gateway_rate_registers firmware (#373: a capture showed GivTCP writing
# them at 0x11; HR111/112 read 0 on a Gateway). Not the rest of the HR(300-359) AC-config
# writes (311 export priority, 317 EPS): no Gateway evidence for those.
WRITE_SAFE_GATEWAY_RATE: frozenset[int] = frozenset({313, 314})


def write_safe_registers(model: Model | None, arm_fw: int | None = None) -> frozenset[int]:
    """Registers this model/firmware permits at the normal (non-installer) write tier.

    Encapsulates the model→set decision previously duplicated across client.py's two
    write methods: EMS / three-phase / single-phase base selection, plus the AC-config
    union gated on has_ac_config_block AND NOT is_three_phase (AC_3PH has the block but
    remaps those controls — #295/#296/#297), plus the model=None → single-phase
    conservative fallback (has_capability returns False for None, so an undetected
    client falls through every branch — no special case needed). Does NOT include
    INSTALLER_WRITE_REGISTERS: the installer tier is a danger classification unioned at the
    client boundary (see :func:`installer_write_registers` for its few model-gated registers). ``arm_fw`` gates the
    battery pause registers (see :func:`battery_pause_write_registers`), and matters
    through has_extended_slots (HYBRID_GEN3 above fw 302), which moves charge slot 2 from
    HR(31/32) to HR(243/244) on single-phase 10-slot models.

    Callers pass the resolved ``caps.device_type`` (not the ``caps`` object) — this gate
    keys off the model directly, unlike the polling path's ``getattr(caps, name)`` in
    client.load_config(), which routes through the instance properties so tests can
    PropertyMock a not-yet-confirmed capability. There is no such test seam on the write
    path, so keying off the model is the simpler, equivalent choice here.
    """
    if has_capability("is_ems", model):
        safe = WRITE_SAFE_EMS
    elif has_capability("is_three_phase", model):
        safe = WRITE_SAFE_THREE_PHASE
    else:
        safe = WRITE_SAFE_SINGLE_PHASE
    if has_capability("has_ac_config_block", model) and not has_capability("is_three_phase", model):
        safe = safe | WRITE_SAFE_AC_CONFIG
    if model is not None and has_extended_slots(model, arm_fw) and not has_capability("is_three_phase", model):
        safe = (safe - _LEGACY_CHARGE_SLOT_2) | WRITE_SAFE_EXTENDED_CHARGE_SLOT_2
    if has_capability("has_slot_target_soc", model, arm_fw):
        safe = safe | WRITE_SAFE_SLOT_TARGETS
    if has_capability("has_gateway_rate_registers", model, arm_fw):
        safe = safe | WRITE_SAFE_GATEWAY_RATE
    if model in _THREE_PHASE_AC_LIMIT_MODELS:
        safe = safe | WRITE_SAFE_THREE_PHASE_AC_LIMITS
    return safe | battery_pause_write_registers(model, arm_fw)


# Installer-tier registers confined to specific models. The rest of the installer tier is a
# universal danger classification; a register listed here has no write evidence on any
# model, so it is admitted only on the model its evidence-gathering test targets.
#   HR26 grid_port_max_power_output: single-phase Gen 3 only (#423, hass#307). Present
#   and readable; whether a write is accepted, whether it governs export, and whether it
#   survives a reboot are all unvalidated. Widen only on write evidence from another model.
_INSTALLER_MODEL_GATES: dict[int, frozenset[Model]] = {
    26: frozenset({Model.HYBRID_GEN3}),
}


# A model-gated register is admitted only when addressed to the inverter itself. Battery
# packs sit at 0x32-0x37 (the legacy inverter address), so an explicit 0x32 could land on a
# pack instead.
_INVERTER_DEVICE_ADDRESS = 0x11


def model_gated_write_permitted(register: int, model: Model | None, device_address: int = 0x11) -> bool:
    """Whether a write to ``register`` may go to ``model`` at ``device_address``.

    False only for a register in ``_INSTALLER_MODEL_GATES`` whose model set excludes
    ``model``, or that is addressed anywhere other than the inverter (0x11). Checked at the
    client's send boundary, so a raw ``Client.execute()`` can't write a
    model-gated register to the wrong model or device.
    """
    gate = _INSTALLER_MODEL_GATES.get(register)
    return gate is None or (model in gate and device_address == _INVERTER_DEVICE_ADDRESS)


def installer_write_registers(model: Model | None) -> frozenset[int]:
    """Installer-tier registers this model may write, on top of :func:`write_safe_registers`.

    Every register in ``INSTALLER_WRITE_REGISTERS`` except those in
    ``_INSTALLER_MODEL_GATES`` whose model set excludes ``model``. Fails closed: an
    undetected client (``None``) gets none of the gated registers.
    """
    return frozenset(r for r in INSTALLER_WRITE_REGISTERS if model_gated_write_permitted(r, model))
