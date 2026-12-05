"""The story case and the working simulator share the same evidence."""
from data.generate_data import generate
from engine.detect import detect_exceptions
from engine.knowledge import load_knowledge
from engine.scenario import prepare_shadow_case
from engine.billing import build_billing_run, can_release
from engine.decisions import apply_decision, create_field_order, dispatch_field_order, record_field_reread, approve_field_reread
from pathlib import Path
from streamlit.testing.v1 import AppTest


def test_shadow_case_reaches_detector_with_consistent_history():
    original = generate(seed=42, n_accounts=500, current_period="2026-11", write_csv=False)
    data, meter = prepare_shadow_case(original, "2026-11")
    records = data["readings"]
    current = records[(records.meter_id == meter) & (records.billing_period == "2026-11")].iloc[0]
    history = records[(records.meter_id == meter) & (records.billing_period < "2026-11")]
    assert (current.previous_reading, current.current_reading, current.units_consumed) == (8100, 8844, 744)
    assert len(history) == 12 and history.units_consumed.mean() == 240
    flagged = detect_exceptions(records, data["customers"], data["meters"], load_knowledge(), "2026-11")
    case = flagged[flagged.meter_id == meter].iloc[0]
    assert case.exception_type == "ABNORMAL_SPIKE" and case.ratio == 3.1
    assert not original["truth"].equals(data["truth"])


def test_shadow_story_opens_same_case_in_simulator():
    root = Path(__file__).resolve().parents[1]
    app = AppTest.from_file(str(root / "app.py")).run(timeout=60)
    app.session_state["prepare_shadow_case"] = True
    app.run(timeout=60)
    assert not app.exception
    selected = app.session_state["selected_exception_id"]
    exceptions = app.session_state["exceptions"]
    case = exceptions[exceptions.exception_id == selected].iloc[0]
    assert (case.previous_reading, case.current_reading, case.units_consumed) == (8100, 8844, 744)
    assert app.session_state["learner_mode"]


def test_shadow_story_arrives_as_console_alert():
    root = Path(__file__).resolve().parents[1]
    app = AppTest.from_file(str(root / "app.py")).run(timeout=60)
    app.session_state["prepare_shadow_case"] = True
    app.session_state["shadow_to_console"] = True
    app.run(timeout=60)
    assert not app.exception
    assert app.session_state["sim_mission_id"] == "usage_spike"
    assert app.session_state["sim_mission_phase"] == "alert"
    assert any(button.label == "Open alert and investigate →" for button in app.button)


def test_shadow_case_field_result_then_billing():
    original = generate(seed=42, n_accounts=500, current_period="2026-11", write_csv=False)
    data, meter = prepare_shadow_case(original, "2026-11")
    knowledge = load_knowledge()
    detected = detect_exceptions(data["readings"], data["customers"], data["meters"], knowledge, "2026-11")
    case = detected[detected.meter_id == meter].copy()
    identifier = case.iloc[0].exception_id
    assert not can_release(case)[0]
    case, log = apply_decision(case, [], identifier, "Accept", None, "Verify the unusually high read", knowledge)
    assert case.iloc[0].status == "Held" and log[0]["actor"]
    case = create_field_order(case, identifier, "Check register display")
    case = dispatch_field_order(case, identifier, "Training technician")
    case = record_field_reread(case, identifier, 8350, "Display and photograph agree")
    assert case.iloc[0].current_reading == 8844
    case, readings = approve_field_reread(case, data["readings"], identifier, "The field evidence confirms 8350")
    assert can_release(case)[0] and case.iloc[0].original_current_reading == 8844
    billable, excluded = build_billing_run(readings, case, data["customers"], "2026-11")
    assert billable.loc[billable.meter_id == meter, "units_billed"].iloc[0] == 250
    assert meter not in set(excluded.meter_id)
