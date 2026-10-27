"""Tests for the declarative capability manifest (Slice A: register semantics, #293)."""

import pytest

from givenergy_modbus.model.inverter import Model
from givenergy_modbus.model.manifest import (
    WRITE_SAFE_AC_CONFIG,
    WRITE_SAFE_BATTERY_PAUSE_MODE,
    WRITE_SAFE_BATTERY_PAUSE_SLOT,
    WRITE_SAFE_EMS,
    WRITE_SAFE_GATEWAY_RATE,
    WRITE_SAFE_SINGLE_PHASE,
    WRITE_SAFE_SLOT_TARGETS,
    WRITE_SAFE_THREE_PHASE,
    battery_energy_source,
    battery_pause_write_registers,
    has_capability,
    has_extended_slots,
    ir44_is_inverter_output,
    pv_string_vi_is_ac_derived,
    write_safe_registers,
)


def test_battery_energy_source_migrated_rows():
    """The #184 routing rows relocated verbatim from _BATTERY_ENERGY_SOURCE."""
    assert battery_energy_source(Model.HYBRID_GEN1, "today") == "alt2"
    assert battery_energy_source(Model.HYBRID_GEN1, "total") == "alt1"
    assert battery_energy_source(Model.AC, "today") == "alt1"
    assert battery_energy_source(Model.ALL_IN_ONE, "today") == "alt1"


def test_battery_energy_source_hybrid_gen2_daily_is_alt1():
    """HYBRID_GEN2 daily energy is at alt1 (IR36/37) like AC/AIO, not GEN1's alt2 (hass#293).

    Total stays undeclared — the Gen2 total register isn't confirmed (alt1 total read 0 on the
    capture; the likely HR4111/4112 wasn't polled), so it routes to an honest None.
    """
    assert battery_energy_source(Model.HYBRID_GEN2, "today") == "alt1"
    assert battery_energy_source(Model.HYBRID_GEN2, "total") is None


def test_battery_energy_source_hybrid_gen3_daily_is_alt1():
    """HYBRID_GEN3 daily energy is at alt1 on every firmware; total stays undeclared (hass#309)."""
    for arm_fw in (None, 302, 316, 318):
        assert battery_energy_source(Model.HYBRID_GEN3, "today", arm_fw) == "alt1"
        assert battery_energy_source(Model.HYBRID_GEN3, "total", arm_fw) is None


def test_battery_energy_source_absent_is_none():
    """Absent model or metric routes to None — the honest no-evidence posture."""
    assert battery_energy_source(Model.AC, "total") is None
    assert battery_energy_source(Model.GATEWAY, "today") is None


def test_battery_energy_source_accepts_fw_param():
    """The arm_fw column exists in the signature from day one (unused in Slice A)."""
    assert battery_energy_source(Model.HYBRID_GEN1, "today", arm_fw=449) == "alt2"


def test_battery_energy_source_hybrid_gen1_arm451_override():
    """GEN1 ARM >= 451 reports daily energy at alt1 and has no confirmed total (hass#321).

    ARM 449 (the fixtures) and an unknown firmware keep the existing GEN1 rows.
    """
    assert battery_energy_source(Model.HYBRID_GEN1, "today", arm_fw=451) == "alt1"
    assert battery_energy_source(Model.HYBRID_GEN1, "total", arm_fw=451) is None
    assert battery_energy_source(Model.HYBRID_GEN1, "today", arm_fw=449) == "alt2"
    assert battery_energy_source(Model.HYBRID_GEN1, "total", arm_fw=449) == "alt1"
    assert battery_energy_source(Model.HYBRID_GEN1, "today") == "alt2"


def test_ir44_identity_overrides():
    """IR44 = inverter output on exactly the evidence-backed models (#293)."""
    assert ir44_is_inverter_output(Model.AC) is True
    assert ir44_is_inverter_output(Model.ALL_IN_ONE) is True
    assert ir44_is_inverter_output(Model.HYBRID_GEN1) is False
    assert ir44_is_inverter_output(Model.HYBRID_GEN3) is False
    assert ir44_is_inverter_output(Model.GATEWAY) is False  # unlisted → status quo


def test_pv_string_vi_is_ac_derived_overrides():
    """v_pv*/i_pv* are not string measurements where PV is metered AC-side (hass#281).

    Evidence is strongest on the AIO: across all 49 states of the `aio_a` fw612 capture
    `v_pv1` is bit-identical to `v_ac1` (tracking together over nine distinct voltages)
    while `i_pv1` takes just two values against 24 distinct `p_pv1` values — neither is
    a coherent string reading. On DC hybrids the V*I product reconciles with `p_pv1`
    and `v_pv1` sits 43-142 V clear of mains, so they keep the fields.

    Model.AC is included on the structural argument rather than corpus evidence: an
    AC-coupled unit has no DC string for those registers to describe. No fixture has a
    generating AC sample (every AC capture reads p_pv1 == 0).

    AC_3PH is deliberately ABSENT despite being is_ac_coupled: ThreePhaseInverter
    carries no model validators, so the routing below never fires there and listing it
    would be a silent no-op rather than a fix.
    """
    assert pv_string_vi_is_ac_derived(Model.ALL_IN_ONE) is True
    assert pv_string_vi_is_ac_derived(Model.AC) is True
    assert pv_string_vi_is_ac_derived(Model.HYBRID_GEN1) is False
    assert pv_string_vi_is_ac_derived(Model.HYBRID_GEN2) is False
    assert pv_string_vi_is_ac_derived(Model.HYBRID_HV_GEN3) is False
    assert pv_string_vi_is_ac_derived(Model.AC_3PH) is False  # see docstring
    assert pv_string_vi_is_ac_derived(Model.GATEWAY) is False  # unlisted → status quo


def _pv_inverter(dtc_hex: str, arm_fw: int):
    """Build a SinglePhaseInverter with the PV string registers primed."""
    from givenergy_modbus.model.inverter import SinglePhaseInverter
    from givenergy_modbus.model.register import HR, IR
    from givenergy_modbus.model.register_cache import RegisterCache

    cache = RegisterCache(
        {
            HR(0): int(dtc_hex, 16),
            HR(21): arm_fw,
            IR(1): 2457,  # v_pv1 245.7
            IR(2): 3808,  # v_pv2 380.8
            IR(8): 30,  # i_pv1 3.0
            IR(9): 52,  # i_pv2 5.2
            IR(18): 862,  # p_pv1
            IR(20): 674,  # p_pv2
        }
    )
    return SinglePhaseInverter.from_register_cache(cache)


def test_pv_string_vi_suppressed_on_aio_power_retained():
    """On the AIO the V/I pair goes None while the power figures stay.

    The power members carry the only real generation reading such an install has.
    """
    inv = _pv_inverter("8001", 612)  # ALL_IN_ONE
    assert inv.v_pv1 is None
    assert inv.v_pv2 is None
    assert inv.i_pv1 is None
    assert inv.i_pv2 is None
    assert inv.p_pv1 == 862
    assert inv.p_pv2 == 674


def test_pv_string_vi_suppressed_on_ac_coupled():
    """Model.AC has no DC string, so the same suppression applies."""
    inv = _pv_inverter("3001", 282)  # Model.AC
    assert inv.v_pv1 is None
    assert inv.i_pv1 is None
    assert inv.p_pv1 == 862


def test_pv_string_vi_retained_on_dc_hybrids():
    """DC hybrids keep the full triplet — the fields are genuine there."""
    for dtc, fw in (("2001", 449), ("2003", 920), ("8102", 500)):
        inv = _pv_inverter(dtc, fw)
        assert inv.v_pv1 == pytest.approx(245.7), dtc
        assert inv.v_pv2 == pytest.approx(380.8), dtc
        assert inv.i_pv1 == pytest.approx(3.0), dtc
        assert inv.i_pv2 == pytest.approx(5.2), dtc


def test_pv_string_vi_suppression_is_idempotent_on_roundtrip():
    """model_validate(model_dump()) must not resurrect the suppressed fields."""
    from givenergy_modbus.model.inverter import SinglePhaseInverter

    inv = _pv_inverter("8001", 612)
    again = SinglePhaseInverter.model_validate(inv.model_dump())
    assert again.v_pv1 is None
    assert again.i_pv1 is None
    assert again.p_pv1 == 862


def _inverter(dtc_hex: str, arm_fw: int, ir44: int = 77, ir45: int = 1, ir46: int = 17083):
    """Build a SinglePhaseInverter with identity registers primed."""
    from givenergy_modbus.model.inverter import SinglePhaseInverter
    from givenergy_modbus.model.register import HR, IR
    from givenergy_modbus.model.register_cache import RegisterCache

    cache = RegisterCache({HR(0): int(dtc_hex, 16), HR(21): arm_fw, IR(44): ir44, IR(45): ir45, IR(46): ir46})
    return SinglePhaseInverter.from_register_cache(cache)


def test_identity_matrix_hybrid_keeps_pv_generation():
    inv = _inverter("2001", 449)  # HYBRID_GEN1
    assert inv.e_pv_generation_today == 7.7
    assert inv.e_pv_generation_total == 8261.9  # uint32(1,17083)/10
    assert inv.e_inverter_out_today is None
    assert inv.e_inverter_out_total is None


def test_identity_matrix_ac_gets_inverter_out():
    inv = _inverter("3001", 282)  # Model.AC
    assert inv.e_inverter_out_today == 7.7
    assert inv.e_inverter_out_total == 8261.9
    assert inv.e_pv_generation_today is None
    assert inv.e_pv_generation_total is None


def test_identity_matrix_aio_gets_inverter_out():
    inv = _inverter("8001", 612)  # ALL_IN_ONE
    assert inv.e_inverter_out_today == 7.7
    assert inv.e_pv_generation_today is None


def test_identity_validator_is_idempotent_on_roundtrip():
    """model_validate(model_dump()) must not destroy the moved identity values (#293)."""
    from givenergy_modbus.model.inverter import SinglePhaseInverter

    inv = _inverter("3001", 282)  # Model.AC, live IR44/45/46
    again = SinglePhaseInverter.model_validate(inv.model_dump())
    assert again.e_inverter_out_today == inv.e_inverter_out_today
    assert again.e_inverter_out_total == inv.e_inverter_out_total
    assert again.e_pv_generation_today is None


def test_identity_unresolvable_keeps_status_quo():
    """No HR(0)/HR(21) → no override → e_pv_generation_* serves as today."""
    from givenergy_modbus.model.inverter import SinglePhaseInverter
    from givenergy_modbus.model.register import IR
    from givenergy_modbus.model.register_cache import RegisterCache

    inv = SinglePhaseInverter.from_register_cache(RegisterCache({IR(44): 77}))
    assert inv.e_pv_generation_today == 7.7
    assert inv.e_inverter_out_today is None


def test_has_capability_is_hv():
    """Relocated verbatim from plant.py's _HV_MODELS (#293 Slice B)."""
    for m in (Model.HYBRID_3PH, Model.AC_3PH, Model.ALL_IN_ONE, Model.HYBRID_HV_GEN3, Model.ALL_IN_ONE_HYBRID):
        assert has_capability("is_hv", m) is True
    for m in (Model.HYBRID_GEN1, Model.AC, Model.EMS):
        assert has_capability("is_hv", m) is False


def test_has_capability_is_three_phase():
    """Relocated from BOTH plant.py and inverter_threephase.py.

    These were independently-maintained duplicates (#293 Slice B).
    """
    for m in (Model.HYBRID_3PH, Model.AC_3PH, Model.AIO_COMMERCIAL, Model.ALL_IN_ONE_HYBRID):
        assert has_capability("is_three_phase", m) is True
    # Both residential HV families are single-phase: ALL_IN_ONE (#105) and, since the
    # first 81xx field capture, HYBRID_HV_GEN3 (hass#295).
    assert has_capability("is_three_phase", Model.ALL_IN_ONE) is False
    assert has_capability("is_three_phase", Model.HYBRID_HV_GEN3) is False


def test_has_capability_is_ac_coupled():
    """Relocated from inverter.py's AC_COUPLED_MODELS (#293 Slice B)."""
    assert has_capability("is_ac_coupled", Model.AC) is True
    assert has_capability("is_ac_coupled", Model.AC_3PH) is True
    assert has_capability("is_ac_coupled", Model.HYBRID_GEN1) is False


def test_has_capability_has_ac_config_block():
    """Relocated from plant.py's _AC_CONFIG_BLOCK_MODELS (#293 Slice B)."""
    for m in (Model.AC, Model.AC_3PH, Model.ALL_IN_ONE):
        assert has_capability("has_ac_config_block", m) is True
    assert has_capability("has_ac_config_block", Model.HYBRID_GEN1) is False


def test_has_capability_empty_placeholder_facts():
    """Three empty placeholder capability sets from plant.py.

    No model has been confirmed to answer these blocks on real hardware yet (#293 Slice B).
    """
    for name in ("has_smart_load_block", "has_hv_cabinet_block", "has_peak_shaving_block"):
        assert has_capability(name, Model.HYBRID_GEN1) is False
        assert has_capability(name, Model.ALL_IN_ONE) is False


def test_has_capability_unknown_name_raises():
    """A typo in the fact name fails loudly, not silently (deliberate — see manifest.py)."""
    with pytest.raises(KeyError):
        has_capability("has_typo_block", Model.HYBRID_GEN1)


def test_has_extended_slots_unconditional_models():
    for m in (Model.HYBRID_GEN4, Model.ALL_IN_ONE, Model.ALL_IN_ONE_HYBRID, Model.HYBRID_HV_GEN3):
        assert has_extended_slots(m) is True
        assert has_extended_slots(m, arm_fw=1) is True  # unconditional — fw irrelevant


def test_has_extended_slots_hybrid_gen3_firmware_gate():
    """HYBRID_GEN3 extended slots gate at firmware 302.

    This task fixes the firmware-gating rule, matching slot_map.py (#293 Slice B).
    """
    assert has_extended_slots(Model.HYBRID_GEN3) is False  # arm_fw=None
    assert has_extended_slots(Model.HYBRID_GEN3, arm_fw=302) is False
    assert has_extended_slots(Model.HYBRID_GEN3, arm_fw=303) is True


def test_has_extended_slots_non_extended_models():
    for m in (Model.HYBRID_GEN1, Model.HYBRID_GEN2, Model.AC, Model.EMS):
        assert has_extended_slots(m) is False
        assert has_extended_slots(m, arm_fw=999) is False


def test_capabilities_gained_is_ems_and_is_gateway():
    """Extends Slice B's CAPABILITIES table — is_ems/is_gateway were never migrated (#293 Slice C1)."""
    assert has_capability("is_ems", Model.EMS) is True
    assert has_capability("is_ems", Model.EMS_COMMERCIAL) is True
    assert has_capability("is_ems", Model.HYBRID_GEN1) is False
    assert has_capability("is_gateway", Model.GATEWAY) is True
    assert has_capability("is_gateway", Model.HYBRID_GEN1) is False


def test_load_config_three_phase_ranges_exact_values():
    from givenergy_modbus.model.manifest import (
        LOAD_CONFIG_THREE_PHASE_RANGES,
        RegisterRange,
    )

    assert LOAD_CONFIG_THREE_PHASE_RANGES == [
        RegisterRange("HR", 1000, 60),
        RegisterRange("HR", 1060, 60),
        RegisterRange("HR", 1120, 5),
    ]


def test_load_config_ranges_exact_values():
    from givenergy_modbus.model.manifest import (
        LOAD_CONFIG_RANGES,
        RegisterRange,
    )

    assert LOAD_CONFIG_RANGES == {
        "has_smart_load_block": [RegisterRange("HR", 540, 60)],
        "has_hv_cabinet_block": [RegisterRange("HR", 499, 12)],
        "has_peak_shaving_block": [RegisterRange("HR", 20000, 52)],
        "has_ac_config_block": [RegisterRange("HR", 300, 60)],
        "polls_hr300_for_pause": [RegisterRange("HR", 300, 60)],
        "is_ems": [RegisterRange("HR", 2040, 36)],
        "has_gateway_rate_registers": [RegisterRange("HR", 300, 60)],
    }


def test_refresh_ir_ranges_exact_values():
    from givenergy_modbus.model.manifest import (
        REFRESH_IR_RANGES,
        RegisterRange,
    )

    assert REFRESH_IR_RANGES["is_ems"] == [RegisterRange("IR", 0, 60), RegisterRange("IR", 2040, 55)]
    assert REFRESH_IR_RANGES["is_three_phase"] == [
        RegisterRange("IR", 1000, 60),
        RegisterRange("IR", 1060, 60),
        RegisterRange("IR", 1120, 60),
        RegisterRange("IR", 1180, 60),
        RegisterRange("IR", 1240, 60),
        RegisterRange("IR", 1300, 60),
        RegisterRange("IR", 1360, 54),
    ]
    assert REFRESH_IR_RANGES["is_gateway"] == [
        RegisterRange("IR", 1600, 60),
        RegisterRange("IR", 1660, 60),
        RegisterRange("IR", 1720, 60),
        RegisterRange("IR", 1780, 60),
        RegisterRange("IR", 1840, 20),
    ]


def test_gated_ranges_returns_only_true_facts():
    """AC is has_ac_config_block + is_ems=False → exactly the HR(300,60) entry."""
    from givenergy_modbus.model.manifest import (
        LOAD_CONFIG_RANGES,
        RegisterRange,
        gated_ranges,
    )

    ranges = gated_ranges(LOAD_CONFIG_RANGES, Model.AC)
    assert ranges == [RegisterRange("HR", 300, 60)]


def test_gated_ranges_ems_model():
    from givenergy_modbus.model.manifest import (
        LOAD_CONFIG_RANGES,
        RegisterRange,
        gated_ranges,
    )

    ranges = gated_ranges(LOAD_CONFIG_RANGES, Model.EMS)
    assert ranges == [RegisterRange("HR", 2040, 36)]


def test_gated_ranges_no_facts_true():
    from givenergy_modbus.model.manifest import (
        LOAD_CONFIG_RANGES,
        gated_ranges,
    )

    ranges = gated_ranges(LOAD_CONFIG_RANGES, Model.HYBRID_GEN1)
    assert ranges == []


def test_gated_ranges_accepts_none_model():
    """Model | None consistent with has_capability's own None-safety (#293 Slice B)."""
    from givenergy_modbus.model.manifest import (
        LOAD_CONFIG_RANGES,
        gated_ranges,
    )

    assert gated_ranges(LOAD_CONFIG_RANGES, None) == []


def test_write_safe_ac_config_membership_and_disjointness():
    """Permanent #297 pins at the manifest level.

    The AC-config block is exactly HR311/313/314/317 and is in NEITHER base set
    (it only arrives via the union).
    """
    assert WRITE_SAFE_AC_CONFIG == frozenset({311, 313, 314, 317})
    assert WRITE_SAFE_AC_CONFIG.isdisjoint(WRITE_SAFE_SINGLE_PHASE)
    assert WRITE_SAFE_AC_CONFIG.isdisjoint(WRITE_SAFE_THREE_PHASE)
    assert WRITE_SAFE_AC_CONFIG.isdisjoint(WRITE_SAFE_EMS)


def test_write_safe_single_phase_literal_pin():
    """Hardcoded regression fence for the write allowlist (#293 Slice D).

    An edit to the collapsed range/comprehension expressions that shifts a register
    must fail here, not silently change what's writable. Enumerated in full,
    deliberately not derived.
    """
    assert WRITE_SAFE_SINGLE_PHASE == frozenset(
        {20, 27, 29, 31, 32, 35, 36, 37, 38, 39, 40, 44, 45, 50, 56, 57, 59, 94, 95, 96,
         110, 111, 112, 114, 116, 163, 166,
         246, 247, 249, 250, 252, 253, 255, 256, 258, 259, 261, 262, 264, 265, 267, 268,
         276, 277, 279, 280, 282, 283, 285, 286, 288, 289, 291, 292, 294, 295, 297, 298}
    )  # fmt: skip


def test_write_safe_three_phase_literal_pin():
    """Hardcoded regression fence for the three-phase write allowlist (#293 Slice D)."""
    assert WRITE_SAFE_THREE_PHASE == frozenset(
        {20, 27, 29, 35, 36, 37, 38, 39, 40, 50, 59, 111, 112, 114, 163, 166,
         246, 247, 249, 250, 252, 253, 255, 256, 258, 259, 261, 262, 264, 265, 267, 268,
         276, 277, 279, 280, 282, 283, 285, 286, 288, 289, 291, 292, 294, 295, 297, 298,
         1078, 1109, 1111, 1112, 1113, 1114, 1115, 1116, 1118, 1119, 1120, 1121, 1122, 1123}
    )  # fmt: skip


def test_write_safe_registers_model_matrix():
    """The base-set selection: EMS → EMS set, three-phase → 3ph set, else single-phase.

    AC/AIO additionally get the AC-config union (#295).
    """
    assert write_safe_registers(Model.EMS) == WRITE_SAFE_EMS
    assert write_safe_registers(Model.EMS_COMMERCIAL) == WRITE_SAFE_EMS
    assert write_safe_registers(Model.HYBRID_3PH) == WRITE_SAFE_THREE_PHASE | WRITE_SAFE_SLOT_TARGETS | {1108, 1110}
    assert write_safe_registers(Model.HYBRID_GEN1) == WRITE_SAFE_SINGLE_PHASE
    assert write_safe_registers(Model.AC) == WRITE_SAFE_SINGLE_PHASE | WRITE_SAFE_AC_CONFIG
    # ALL_IN_ONE is 10-slot: charge slot 2 is HR(243/244), not HR(31/32) (giv_tcp#619).
    assert write_safe_registers(Model.ALL_IN_ONE) == (
        (WRITE_SAFE_SINGLE_PHASE - {31, 32})
        | {243, 244}
        | WRITE_SAFE_AC_CONFIG
        | WRITE_SAFE_SLOT_TARGETS
        | WRITE_SAFE_BATTERY_PAUSE_MODE
        | WRITE_SAFE_BATTERY_PAUSE_SLOT
    )


def test_write_safe_slot_targets_gated_to_has_slot_target_soc_models():
    """HR 242 + 3k / 272 + 3k reach Gate 1 only on has_slot_target_soc models (#440, hass#319).

    Not via the universal single-phase set: an undetected client, a two-slot model, Gen 3 on
    its two-slot firmware, or a model whose layout is in question never gets them, whatever
    slot map the caller passes to the command.
    """
    assert WRITE_SAFE_SLOT_TARGETS == frozenset({*range(242, 270, 3), *range(272, 300, 3)})
    assert WRITE_SAFE_SLOT_TARGETS.isdisjoint(WRITE_SAFE_SINGLE_PHASE | WRITE_SAFE_THREE_PHASE | WRITE_SAFE_EMS)
    for model, arm_fw in (
        (Model.ALL_IN_ONE, None), (Model.HYBRID_GEN4, None), (Model.HYBRID_HV_GEN3, None),
        (Model.HYBRID_GEN3, 303), (Model.HYBRID_3PH, None), (Model.AC_3PH, None),
    ):  # fmt: skip
        assert WRITE_SAFE_SLOT_TARGETS <= write_safe_registers(model, arm_fw), model
    for model, arm_fw in (
        (None, 999), (Model.HYBRID_GEN1, 999), (Model.HYBRID, 999), (Model.HYBRID_GEN2, 999),
        (Model.HYBRID_GEN3, 302), (Model.HYBRID_GEN3, None), (Model.AC, 999),
        (Model.ALL_IN_ONE_HYBRID, 999), (Model.AIO_COMMERCIAL, 999), (Model.EMS, 999),
    ):  # fmt: skip
        assert WRITE_SAFE_SLOT_TARGETS.isdisjoint(write_safe_registers(model, arm_fw)), model


def test_polls_hr300_for_pause_is_gen3_only():
    assert {m for m in Model if has_capability("polls_hr300_for_pause", m, 316)} == {Model.HYBRID_GEN3}


def test_battery_pause_writable_models_at_gen3_firmware():
    """The Gen 3 firmware gate must not leak to other models, e.g. HYBRID_HV_GEN3 on 3xx."""
    assert {m for m in Model if battery_pause_write_registers(m, 316)} == {
        Model.ALL_IN_ONE,
        Model.AC,
        Model.HYBRID_GEN1,
        Model.HYBRID_GEN2,
        Model.HYBRID_GEN3,
    }


@pytest.mark.parametrize("arm_fw", [None, 300, 315, 316, 317, 399, 400])
def test_gen3_pause_read_and_write_gates_agree(arm_fw):
    """Never poll pause state the user can't write, nor accept writes that can't be read back."""
    from givenergy_modbus.model.manifest import LOAD_CONFIG_RANGES, gated_ranges

    readable = has_capability("polls_hr300_for_pause", Model.HYBRID_GEN3, arm_fw)
    assert readable is bool(battery_pause_write_registers(Model.HYBRID_GEN3, arm_fw))
    assert readable is bool(gated_ranges(LOAD_CONFIG_RANGES, Model.HYBRID_GEN3, arm_fw))


def test_write_safe_registers_gen3_excludes_ac_output():
    # Gen 3 above fw 302 is 10-slot, so charge slot 2 is HR(243/244) either side of the gate.
    # Below the gate: the 10-slot base set only.
    extended = (WRITE_SAFE_SINGLE_PHASE - {31, 32}) | {243, 244} | WRITE_SAFE_SLOT_TARGETS
    assert write_safe_registers(Model.HYBRID_GEN3, arm_fw=315) == extended
    # On the gate: pause registers only, no AC-output controls (HR311/313/314/317).
    assert write_safe_registers(Model.HYBRID_GEN3, arm_fw=316) == extended | {318, 319, 320}


def test_write_safe_registers_ac_3ph_no_ac_config_union():
    """The load-bearing guard: AC_3PH HAS has_ac_config_block but is three-phase.

    It remaps those controls to the 1000-range, so it must NOT get the HR300-359
    union (#295/#296; pinned behaviourally in test_client_write_safety.py too).
    """
    result = write_safe_registers(Model.AC_3PH)
    # Per-slot target SOCs (#440), and its rate controls at their 3ph homes.
    assert result == WRITE_SAFE_THREE_PHASE | WRITE_SAFE_SLOT_TARGETS | {1108, 1110}
    for reg in (311, 313, 314, 317):
        assert reg not in result


def test_three_phase_ac_limits_only_on_3ph_models():
    """HR 1110/1108 go to HYBRID_3PH and AC_3PH only, not every three-phase-decoded model.

    GivTCP writes the All in One-HY's rate at HR 313/314 (giv_tcp#630/#645) and refuses
    AIO_COMMERCIAL, so neither gets the three-phase pair.
    """
    assert {1108, 1110}.isdisjoint(WRITE_SAFE_THREE_PHASE)
    for model in (Model.HYBRID_3PH, Model.AC_3PH):
        assert {1108, 1110} <= write_safe_registers(model)
    for model in (Model.ALL_IN_ONE_HYBRID, Model.AIO_COMMERCIAL, Model.HYBRID_HV_GEN3, Model.GATEWAY, None):
        assert {1108, 1110}.isdisjoint(write_safe_registers(model)), model


def test_write_safe_registers_hybrid_hv_gen3_re_addresses_the_same_slot_controls():
    """Family 81's write surface follows its reclassification — a 1:1 re-addressing (hass#295).

    Reclassifying HYBRID_HV_GEN3 as single-phase moves it off WRITE_SAFE_THREE_PHASE, and
    that is deliberate rather than incidental. The three-phase set is *derived* from the
    single-phase one by swapping seven controls (four slot pairs plus three scalars) for
    their 1000-range equivalents, so the switch authorises the same controls at the
    addresses this model now decodes through — it does not add new ones.

    Pinned per review on #412: an unnoticed change here silently redirects writes on real
    hardware, which is the one failure mode in this file worth a dedicated fence.
    """
    result = write_safe_registers(Model.HYBRID_HV_GEN3)
    # 10-slot: charge slot 2 moves from HR(31/32) to HR(243/244) (giv_tcp#619), plus the
    # per-slot target SOCs (#440).
    assert result == (WRITE_SAFE_SINGLE_PHASE - {31, 32}) | {243, 244} | WRITE_SAFE_SLOT_TARGETS

    # Not in has_ac_config_block, so no HR(300-359) union — it is a DC-coupled hybrid.
    assert not (result & WRITE_SAFE_AC_CONFIG)

    # The swap, both directions. Left column is what the single-phase layout addresses;
    # right column is the 1000-range twin the three-phase layout used for the same control.
    for single_phase_reg, three_phase_twin in (
        (94, 1113),  # charge slot 1 start
        (95, 1114),  # charge slot 1 end
        (243, 1115),  # charge slot 2 start (10-slot address; HR(31) on 2-slot models)
        (244, 1116),  # charge slot 2 end (10-slot address; HR(32) on 2-slot models)
        (56, 1118),  # discharge slot 1 start
        (57, 1119),  # discharge slot 1 end
        (44, 1120),  # discharge slot 2 start
        (45, 1121),  # discharge slot 2 end
        (96, 1112),  # enable_charge / AC_CHARGE_ENABLE
        (110, 1109),  # battery_soc_reserve
        (116, 1111),  # charge_target_soc
    ):
        assert single_phase_reg in result
        assert three_phase_twin not in result
        assert single_phase_reg not in WRITE_SAFE_THREE_PHASE
        assert three_phase_twin in WRITE_SAFE_THREE_PHASE


def test_hybrid_hv_gen3_slot_map_addresses_are_all_write_safe():
    """The coherence invariant: a model must be able to WRITE the slots it addresses.

    `slot_map` and `write_safe_registers()` are selected by different predicates
    (`has_extended_slots` and `is_three_phase` respectively), so they can in principle
    disagree. If they do, the command layer computes a slot address the allowlist then
    refuses, and the model silently loses slot control altogether.

    This is why leaving family 81 on the three-phase allowlist would not have been the
    conservative choice it looks like: post-reclassification its slot_map is
    EXTENDED_SLOTS (HR94/95, 243/244, 56/57, 44/45), none of which the three-phase
    allowlist contains — so every set_charge_slot() call would have been rejected.
    """
    from givenergy_modbus.model.inverter_threephase import select_inverter
    from givenergy_modbus.model.register import HR
    from givenergy_modbus.model.register_cache import RegisterCache

    cache = RegisterCache()
    cache.update({HR(0): 0x8102, HR(21): 500})
    inverter = select_inverter(Model.HYBRID_HV_GEN3, cache)

    slot_registers = {
        reg for pair in (*inverter.slot_map.charge_slots, *inverter.slot_map.discharge_slots) for reg in pair
    }
    allowed = write_safe_registers(Model.HYBRID_HV_GEN3)
    assert slot_registers <= allowed, f"unwritable slot addresses: {sorted(slot_registers - allowed)}"

    # The counterfactual, asserted rather than described: the three-phase allowlist
    # cannot address this model's slots at all.
    assert sorted(slot_registers - WRITE_SAFE_THREE_PHASE) == [44, 45, 56, 57, 94, 95, 243, 244]


@pytest.mark.parametrize(
    ("model", "arm_fw", "slot_2"),
    [
        # 2-slot models keep the legacy pair.
        (Model.HYBRID_GEN1, 449, {31, 32}),
        (Model.HYBRID_GEN2, 920, {31, 32}),
        (Model.AC, 282, {31, 32}),
        (Model.HYBRID_GEN3, 302, {31, 32}),  # Gen 3 at or below the 10-slot firmware gate
        (None, None, {31, 32}),  # undetected: conservative single-phase fallback, unchanged
        # 10-slot single-phase models: slot 2 at HR(243/244), legacy pair blocked (giv_tcp#619).
        (Model.HYBRID_GEN3, 303, {243, 244}),
        (Model.HYBRID_GEN4, None, {243, 244}),
        (Model.ALL_IN_ONE, 620, {243, 244}),
        (Model.HYBRID_HV_GEN3, 500, {243, 244}),
        # Three-phase addresses slot 2 at HR(1115/1116): neither pair.
        (Model.ALL_IN_ONE_HYBRID, 999, set()),
        (Model.HYBRID_3PH, 999, set()),
    ],
)
def test_charge_slot_2_pair_follows_the_slot_map(model, arm_fw, slot_2):
    assert write_safe_registers(model, arm_fw) & {31, 32, 243, 244} == frozenset(slot_2)


def test_write_safe_matches_slot_map_charge_slot_2():
    """Coherence: the write gate admits exactly the slot-2 pair the model's slot map writes to."""
    from givenergy_modbus.model.inverter_threephase import select_inverter
    from givenergy_modbus.model.register import HR
    from givenergy_modbus.model.register_cache import RegisterCache

    for model, dtc, arm_fw in (
        (Model.HYBRID_GEN1, 0x2001, 449),
        (Model.HYBRID_GEN3, 0x2001, 302),
        (Model.HYBRID_GEN3, 0x2001, 303),
        (Model.ALL_IN_ONE, 0x8001, 620),
        (Model.HYBRID_HV_GEN3, 0x8102, 500),
        (Model.HYBRID_GEN4, 0x8301, 1),
    ):
        inverter = select_inverter(model, RegisterCache({HR(0): dtc, HR(21): arm_fw}))
        pair = set(inverter.slot_map.charge_slots[1])
        allowed = write_safe_registers(model, arm_fw)
        assert pair <= allowed, (model, arm_fw, pair)
        assert not ({31, 32, 243, 244} - pair) & allowed, (model, arm_fw)


@pytest.mark.parametrize(
    ("model", "arm_fw", "admitted"),
    [
        (Model.ALL_IN_ONE, 620, True),
        (Model.HYBRID_GEN4, None, True),
        (Model.HYBRID_HV_GEN3, 500, True),
        (Model.HYBRID_GEN3, 303, True),
        (Model.HYBRID_3PH, None, True),
        (Model.AC_3PH, None, True),
        (Model.HYBRID_GEN3, 302, False),  # 2-slot firmware: single HR 116 target only
        (Model.HYBRID_GEN1, 449, False),
        (Model.HYBRID_GEN2, 920, False),
        (Model.AC, 282, False),
        (Model.ALL_IN_ONE_HYBRID, 999, False),  # layout in question (giv_tcp#621)
        (Model.AIO_COMMERCIAL, 999, False),
        (Model.GATEWAY, 14, True),  # 10-slot (register map v4.1.6; HR(240,60) answers)
        (Model.EMS, 1036, False),
        (None, None, False),
    ],
)
def test_slot_target_socs_follow_the_ten_slot_layout(model, arm_fw, admitted):
    assert WRITE_SAFE_SLOT_TARGETS == frozenset({*range(242, 270, 3), *range(272, 300, 3)})
    allowed = write_safe_registers(model, arm_fw)
    if admitted:
        assert WRITE_SAFE_SLOT_TARGETS <= allowed
    else:
        assert WRITE_SAFE_SLOT_TARGETS.isdisjoint(allowed)


@pytest.mark.parametrize(("arm_fw", "admitted"), [(14, True), (13, False), (15, False), (None, False)])
def test_write_safe_gateway_is_single_phase_plus_rate_pair_on_gaaa0014(arm_fw, admitted):
    """Gateway: the single-phase set, plus HR313/314 (#373/#427) only on GAAA0014.

    The single-phase set is what it always had by fallthrough. Not HR311/317 (export
    priority, EPS): no Gateway evidence, so the Gateway is deliberately not in
    has_ac_config_block.
    """
    assert WRITE_SAFE_GATEWAY_RATE == {313, 314}
    expected = WRITE_SAFE_SINGLE_PHASE | (WRITE_SAFE_GATEWAY_RATE if admitted else frozenset())
    if arm_fw is not None and arm_fw > 13:
        # 10-slot above fw 13 (#444): charge slot 2 at HR(243/244), and per-slot targets.
        expected = (expected - {31, 32}) | {243, 244} | WRITE_SAFE_SLOT_TARGETS
    assert write_safe_registers(Model.GATEWAY, arm_fw) == expected
    assert has_extended_slots(Model.GATEWAY, arm_fw) is (arm_fw is not None and arm_fw > 13)
    assert {311, 317}.isdisjoint(write_safe_registers(Model.GATEWAY, arm_fw))
    assert not has_capability("has_ac_config_block", Model.GATEWAY)


def test_write_safe_registers_undetected_falls_back_to_single_phase():
    """model=None (undetected client) → conservative single-phase base, no AC-config union.

    Falls out of has_capability's None→False contract, not a special case (#296).
    """
    assert write_safe_registers(None) == WRITE_SAFE_SINGLE_PHASE


def test_write_safe_registers_firmware_gates_pause_mode():
    """arm_fw adds the battery pause registers on gated models, and only there."""
    assert write_safe_registers(Model.HYBRID_GEN1, arm_fw=449) == WRITE_SAFE_SINGLE_PHASE | {318}
    assert write_safe_registers(Model.HYBRID_GEN1, arm_fw=186) == WRITE_SAFE_SINGLE_PHASE
    assert write_safe_registers(Model.HYBRID_GEN1) == WRITE_SAFE_SINGLE_PHASE
    assert write_safe_registers(Model.AC, arm_fw=200) == WRITE_SAFE_SINGLE_PHASE | WRITE_SAFE_AC_CONFIG | {318}


def test_battery_pause_registers_are_in_no_base_set():
    """Pause registers only ever arrive via the gate, never via a base or block set."""
    pause = WRITE_SAFE_BATTERY_PAUSE_MODE | WRITE_SAFE_BATTERY_PAUSE_SLOT
    assert pause == frozenset({318, 319, 320})
    for base in (WRITE_SAFE_SINGLE_PHASE, WRITE_SAFE_THREE_PHASE, WRITE_SAFE_EMS, WRITE_SAFE_AC_CONFIG):
        assert pause.isdisjoint(base)


@pytest.mark.parametrize(
    ("model", "arm_fw", "expected"),
    [
        # All-in-One: mode + slot, not firmware-gated.
        (Model.ALL_IN_ONE, None, {318, 319, 320}),
        (Model.ALL_IN_ONE, 1, {318, 319, 320}),
        # AC: mode only, from ARM fw 200. No pause slot on this model.
        (Model.AC, 199, set()),
        (Model.AC, 200, {318}),
        (Model.AC, 999, {318}),
        # Gen 1 hybrid: mode only, from ARM fw 187 (giv_tcp#441). Slot unconfirmed.
        (Model.HYBRID_GEN1, 186, set()),
        (Model.HYBRID_GEN1, 187, {318}),
        (Model.HYBRID_GEN1, 449, {318}),
        (Model.HYBRID_GEN1, 499, {318}),
        # Capped: resolve_model() files unknown "20" lineages under GEN1, so fail closed.
        (Model.HYBRID_GEN1, 500, set()),
        (Model.HYBRID_GEN1, 1050, set()),
        # Gen 3 hybrid: mode + slot, on ARM fw 316 only (#446).
        (Model.HYBRID_GEN3, 302, set()),
        (Model.HYBRID_GEN3, 315, set()),
        (Model.HYBRID_GEN3, 316, {318, 319, 320}),
        (Model.HYBRID_GEN3, 317, set()),
        (Model.HYBRID_GEN3, 399, set()),
        (Model.HYBRID_GEN3, 400, set()),
        # Firmware unknown on a gated model fails closed.
        (Model.AC, None, set()),
        (Model.HYBRID_GEN1, None, set()),
        (Model.HYBRID_GEN3, None, set()),
        # No evidence yet, or no pause function at all.
        (Model.HYBRID_GEN2, 920, {318, 319, 320}),
        (Model.HYBRID_GEN2, None, {318, 319, 320}),  # model-level, like the All-in-One
        (Model.HYBRID_HV_GEN3, 999, set()),
        (Model.GATEWAY, 999, set()),
        (Model.AC_3PH, 999, set()),
        (Model.HYBRID_3PH, 999, set()),
        (Model.ALL_IN_ONE_HYBRID, 999, set()),
        (Model.EMS, 999, set()),
        (Model.EMS_COMMERCIAL, 999, set()),
        (Model.HYBRID, 999, set()),  # generic family, e.g. from an old persisted payload
        (Model.HYBRID_GEN4, 999, set()),
        (Model.POLAR, 999, set()),
        (Model.AIO_COMMERCIAL, 999, set()),
        (None, 999, set()),
    ],
)
def test_battery_pause_write_registers(model, arm_fw, expected):
    assert battery_pause_write_registers(model, arm_fw) == frozenset(expected)
    # And the gate result is exactly what write_safe_registers() adds for pause.
    assert write_safe_registers(model, arm_fw) & {318, 319, 320} == frozenset(expected)


@pytest.mark.parametrize(("arm_fw", "polled"), [(None, False), (919, False), (920, True), (921, False)])
def test_gen2_polls_hr300_only_on_the_firmware_seen_to_answer(arm_fw, polled):
    """One Gen 2 on ARM 920 answered HR(300,60) (hass#293); other firmware isn't polled."""
    from givenergy_modbus.model.manifest import LOAD_CONFIG_RANGES, RegisterRange, gated_ranges

    assert has_capability("polls_hr300_for_pause", Model.HYBRID_GEN2, arm_fw) is polled
    expected = [RegisterRange("HR", 300, 60)] if polled else []
    assert gated_ranges(LOAD_CONFIG_RANGES, Model.HYBRID_GEN2, arm_fw) == expected
    # Writes don't depend on the read gate on Gen 2.
    assert battery_pause_write_registers(Model.HYBRID_GEN2, arm_fw) == {318, 319, 320}


def test_firmware_gated_capability_fails_closed_without_a_model_row(monkeypatch):
    """A model added to a firmware-gated capability without its firmware row isn't polled."""
    from givenergy_modbus.model import manifest

    monkeypatch.setitem(
        manifest.CAPABILITIES,
        "polls_hr300_for_pause",
        manifest.CAPABILITIES["polls_hr300_for_pause"] | {Model.HYBRID_GEN4},
    )
    assert has_capability("polls_hr300_for_pause", Model.HYBRID_GEN4, 999) is False
