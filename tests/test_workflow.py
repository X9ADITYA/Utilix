"""Focused tests for the Utilix exception-to-billing workflow."""

import re

import pandas as pd
import pytest

import data.generate_data as generator
from engine.billing import build_billing_run, can_release, tariff_bill
from engine.challenge import build_challenge, detector_flags, score_challenge
from engine.copilot import answer, build_index, retrieve
from engine.decisions import apply_decision, mark_reread_done, supervisor_decision
from engine.detect import detect_exceptions
from engine.explain import explain, rewrite_with_llm
from engine.knowledge import load_knowledge
from engine.llm import generate as generate_llm
from engine.scoring import score_decision, score_scenario, summarise
from engine.simulation import inject_exception


@pytest.fixture(scope="module")
def demo_data(tmp_path_factory):
    """Provide one deterministic synthetic cycle without writing into the repo."""
    original_directory = generator.DATA_DIR
    generator.DATA_DIR = tmp_path_factory.mktemp("synthetic-cycle")
    try:
        data = generator.generate()
    finally:
        generator.DATA_DIR = original_directory
    knowledge = load_knowledge()
    exceptions = detect_exceptions(
        data["readings"], data["customers"], data["meters"], knowledge, "2026-11"
    )
    return data, knowledge, exceptions


def test_detection_matches_all_planted_labels(demo_data):
    """Detect every planted fault and leave all clean seeded rows unflagged."""
    data, _, exceptions = demo_data
    labels = data["truth"].set_index("meter_id")["true_exception"]
    planted = set(data["truth"].loc[data["truth"]["true_exception"] != "NONE", "meter_id"])
    assert len(exceptions) == 30
    assert planted == set(exceptions["meter_id"])
    assert all(labels[row.meter_id] == row.exception_type for row in exceptions.itertuples())
    assert (exceptions["status"] == "Pending").all()
    assert exceptions["anomaly_score"].between(0, 1).all()


def test_tariff_and_explanation_placeholders(demo_data):
    """Use the specified simulated tariff and fill every decision template."""
    data, knowledge, exceptions = demo_data
    assert tariff_bill(1860, "Residential") == 26780
    assert tariff_bill(405, "Residential") == 3785
    for _, row in exceptions.iterrows():
        result = explain(row, data["readings"], knowledge)
        text = " ".join(result[key] for key in ("why", "impact", "next"))
        assert not re.search(r"\{[^}]+\}", text)
        assert result["recommended_action_id"]
    rollover = exceptions[exceptions["subtype"] == "POSSIBLE_ROLLOVER"].iloc[0]
    expected = 100000 - rollover["previous_reading"] + rollover["current_reading"]
    assert rollover["corrected_units"] == expected


def test_detect_subtypes_and_impact_formulas(demo_data):
    """Keep subtype labels and tariff-based impact formulas consistent."""
    _, _, exceptions = demo_data
    counts = exceptions["subtype"].value_counts().to_dict()
    assert counts["POSSIBLE_ROLLOVER"] == 2
    assert counts["POSSIBLE_METER_REPLACEMENT"] == 1
    assert counts["READING_ERROR"] == 2
    assert counts["SEASONAL_PATTERN_MATCH"] == 2
    for row in exceptions.itertuples(index=False):
        if row.exception_type in ("MISSING_READING", "NEGATIVE_CONSUMPTION"):
            expected = tariff_bill(row.avg_units, row.customer_type)
        else:
            expected = (
                tariff_bill(row.units_consumed, row.customer_type)
                - tariff_bill(row.avg_units, row.customer_type)
            )
        assert row.estimated_impact_inr == pytest.approx(expected)


def test_decision_transitions_and_log_shape(demo_data):
    """Exercise accept, reject, hold, re-read, and supervisor transitions."""
    _, knowledge, exceptions = demo_data
    pending = exceptions.copy()
    log = []
    assert can_release(pending)[0] is False
    rollover_id = pending.loc[
        pending["subtype"] == "POSSIBLE_ROLLOVER", "exception_id"
    ].iloc[0]
    with pytest.raises(ValueError, match="reason"):
        apply_decision(pending, log, rollover_id, "Accept", None, "", knowledge)
    pending, log = apply_decision(
        pending, log, rollover_id, "Accept", None, "Rollover evidence checked", knowledge
    )
    assert pending.set_index("exception_id").loc[rollover_id, "status"] == "Resolved"
    assert set(log[0]) == {
        "timestamp", "exception_id", "ai_recommended_action_id",
        "human_decision", "chosen_action_id", "note", "actor",
    }
    assert log[0]["actor"] == "Operations reviewer"

    missing_id = pending.loc[
        pending["exception_type"] == "MISSING_READING", "exception_id"
    ].iloc[0]
    pending, log = apply_decision(
        pending, log, missing_id, "Accept", None, "Reading needs verification", knowledge
    )
    assert pending.set_index("exception_id").loc[missing_id, "status"] == "Held"
    with pytest.raises(ValueError, match="approve"):
        mark_reread_done(pending, missing_id)
    assert pending.set_index("exception_id").loc[missing_id, "status"] == "Held"

    rejected_id = pending.loc[
        pending["status"] == "Pending", "exception_id"
    ].iloc[0]
    with pytest.raises(ValueError, match="reason"):
        apply_decision(pending, log, rejected_id, "Reject", None, "", knowledge)
    pending, log = apply_decision(
        pending, log, rejected_id, "Reject", None, "Needs supervisor review", knowledge
    )
    assert pending.set_index("exception_id").loc[rejected_id, "status"] == "Escalated"
    pending = supervisor_decision(pending, rejected_id, "ESTIMATE", "Use reviewed average")
    assert pending.set_index("exception_id").loc[rejected_id, "status"] == "Resolved"


def test_billing_excludes_unresolved_and_never_bills_invalid_units(demo_data):
    """Block pending exceptions and estimate resolved missing or negative rows."""
    data, _, exceptions = demo_data
    pending = exceptions.copy()
    assert can_release(pending) == (False, "30 exceptions are still pending.")
    resolved = pending.copy()
    resolved["status"] = "Resolved"
    billable, excluded = build_billing_run(
        data["readings"], resolved, data["customers"], "2026-11"
    )
    assert len(billable) == 500
    assert excluded.empty
    assert billable["units_billed"].notna().all()
    assert (billable["units_billed"] >= 0).all()
    assert "Resolved (estimated)" in set(billable["exception_status"])
    assert can_release(resolved)[0] is True


def test_billing_excludes_held_and_escalated(demo_data):
    """Exclude exactly the items that remain held or escalated after review."""
    data, _, exceptions = demo_data
    reviewed = exceptions.copy()
    reviewed["status"] = "Resolved"
    reviewed.loc[reviewed.index[0], "status"] = "Held"
    reviewed.loc[reviewed.index[1], "status"] = "Escalated"
    billable, excluded = build_billing_run(
        data["readings"], reviewed, data["customers"], "2026-11"
    )
    assert len(billable) == 498
    assert set(excluded["meter_id"]) == set(reviewed.iloc[:2]["meter_id"])
    assert len(excluded) == 2


def test_estimate_decision_controls_billing_even_if_a_reading_exists(demo_data):
    """A human-selected estimate must not silently bill the received reading."""
    data, knowledge, exceptions = demo_data
    exception = exceptions.loc[exceptions["exception_type"] == "MISSING_READING"].iloc[0]
    reviewed, _ = apply_decision(
        exceptions, [], exception["exception_id"], "Edit", "BILL_ESTIMATE", "Use reviewed average", knowledge
    )
    readings = data["readings"].copy()
    mask = ((readings["meter_id"] == exception["meter_id"])
            & (readings["billing_period"] == exception["billing_period"]))
    readings.loc[mask, "units_consumed"] = int(exception["avg_units"]) + 100
    bills, _ = build_billing_run(readings, reviewed, data["customers"], exception["billing_period"])
    bill = bills.loc[bills["meter_id"] == exception["meter_id"]].iloc[0]
    assert bill["units_billed"] == pytest.approx(exception["avg_units"])
    assert bill["exception_status"] == "Resolved (estimated)"


def test_challenge_scoring_and_learning_scoring(demo_data):
    """Build the required challenge size and validate learning score levels."""
    data, knowledge, exceptions = demo_data
    challenge = build_challenge(data["readings"], data["truth"], data["customers"])
    assert len(challenge) == 40
    assert int(challenge["is_faulty"].sum()) == 3
    faulty = challenge.loc[challenge["is_faulty"], "meter_id"].tolist()
    score = score_challenge(faulty[:2] + ["MTR-NOT-FAULTY"], challenge)
    assert score == {"found": 2, "false_alarms": 1, "missed": 1}
    clean = challenge.loc[~challenge["is_faulty"], "meter_id"].iloc[0]
    false_flag = exceptions.loc[exceptions["meter_id"] == faulty[2]].copy()
    false_flag.loc[:, "meter_id"] = clean
    detector_output = pd.concat([exceptions[exceptions["meter_id"].isin(faulty[:2])], false_flag])
    flags = detector_flags(challenge, detector_output)
    assert set(flags) == {*faulty[:2], clean}
    assert score_challenge(flags, challenge) == {"found": 2, "false_alarms": 1, "missed": 1}
    assert score_challenge([], challenge) == {"found": 0, "false_alarms": 0, "missed": 3}
    scenario = knowledge["scenarios"][0]
    seasonal = knowledge["scenarios"][-1]
    assert seasonal["history"][0] == 2390
    assert sum(seasonal["history"]) / 12 == 780
    assert seasonal["current_reading"] - seasonal["previous_reading"] == 2480
    result = score_scenario(scenario["correct"], scenario)
    assert result == {"points": 3, "max_points": 3, "feedback": [
        "Exception type: correct.", "Likely cause: correct.", "Best action: correct."
    ]}
    assert summarise([{"points": 49, "max_points": 100}])["level"] == "Beginner"
    assert summarise([{"points": 50, "max_points": 100}])["level"] == "Practitioner"
    assert summarise([{"points": 79, "max_points": 100}])["level"] == "Practitioner"
    assert summarise([{"points": 80, "max_points": 100}])["level"] == "Ready"
    explanation = explain(exceptions.iloc[0], data["readings"], knowledge)
    assert 0 <= score_decision(
        {"cause_id": "wrong", "action_id": "wrong", "treatment": "HOLD"},
        explanation,
    )["points"] <= 3


@pytest.mark.parametrize(
    "exception_type",
    ["MISSING_READING", "NEGATIVE_CONSUMPTION", "ABNORMAL_SPIKE"],
)
def test_simulation_injection_is_copy_and_detectable(demo_data, exception_type):
    """Inject one fault reproducibly without mutating the source frame."""
    data, knowledge, exceptions = demo_data
    original = data["readings"].copy(deep=True)
    clean_meter = next(
        meter for meter in data["meters"]["meter_id"]
        if meter not in set(exceptions["meter_id"])
    )
    updated = inject_exception(
        data["readings"], data["meters"], data["customers"],
        clean_meter, exception_type, "2026-11", seed=1,
    )
    pd.testing.assert_frame_equal(data["readings"], original)
    detected = detect_exceptions(
        updated, data["customers"], data["meters"], knowledge, "2026-11"
    )
    assert len(detected[
        (detected["meter_id"] == clean_meter)
        & (detected["exception_type"] == exception_type)
    ]) == 1
    repeated = inject_exception(
        data["readings"], data["meters"], data["customers"],
        clean_meter, exception_type, "2026-11", seed=1,
    )
    pd.testing.assert_frame_equal(updated, repeated)


def test_simulation_rejects_unknown_input(demo_data):
    """Reject unknown meter IDs and exception types explicitly."""
    data, _, _ = demo_data
    with pytest.raises(ValueError, match="Unknown meter"):
        inject_exception(
            data["readings"], data["meters"], data["customers"],
            "MTR-DOES-NOT-EXIST", "MISSING_READING", "2026-11",
        )
    with pytest.raises(ValueError, match="Unknown exception type"):
        inject_exception(
            data["readings"], data["meters"], data["customers"],
            "MTR-0001", "UNKNOWN", "2026-11",
        )


def test_copilot_retrieval_and_offline_fallback(demo_data, monkeypatch):
    """Answer from local sources and rank the rollover glossary entry first."""
    _, knowledge, _ = demo_data
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    index = build_index(knowledge)
    results = retrieve("what is a rollover", index, k=4)
    assert results[0]["text"].startswith("## Rollover")
    result = answer("What is a rollover?", knowledge)
    assert result["answer"]
    assert result["sources"]
    for question in ("Who won the cricket match?", "How should I cook a meter for dinner?"):
        unknown = answer(question, knowledge)
        assert "Ask me about electricity utility work" in unknown["answer"]
        assert not unknown["sources"]

    for question, term in (
        ("What is AMI?", "Advanced Metering Infrastructure"),
        ("What is VEE?", "validation, estimation, and editing"),
        ("What is a distribution feeder?", "medium-voltage electricity"),
        ("What is a voltage regulator?", "keep voltage within the intended range"),
        ("Difference between MDMS and CIS?", "customer information system"),
        ("Is zero usage the same as a missing reading?", "no reading arrived"),
        ("What do I check first?", "confirming the meter ID"),
    ):
        response = answer(question, knowledge)
        assert term in response["answer"]
        assert response["sources"] and not response["used_llm"]
    assert "Exception Queue" in answer("Why was MTR-9999 flagged?", knowledge)["answer"]


def test_llm_fallback_and_rewrite_number_guard(monkeypatch):
    """Keep local output when no key exists or a rewrite changes a number."""
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    assert generate_llm("system", "prompt") is None
    monkeypatch.setenv("OPENAI_API_KEY", "synthetic-test-key")
    monkeypatch.setattr("engine.llm.generate", lambda *args, **kwargs: "There are 18,601 units.")
    assert rewrite_with_llm("There are 18,600 units.") == "There are 18,600 units."


def test_gemini_uses_flash_lite_and_falls_back_on_billing_error(demo_data, monkeypatch):
    import json
    from io import BytesIO
    from urllib.error import HTTPError

    from engine import llm
    from engine.explain import rewrite_fields

    monkeypatch.setenv("GEMINI_API_KEY", "synthetic-test-key")
    monkeypatch.setenv("OPENAI_API_KEY", "different-test-key")
    requests = []

    def successful_request(request, timeout):
        requests.append(request)
        assert timeout == 8
        return BytesIO(json.dumps({"candidates": [{"finishReason": "STOP", "content": {
            "parts": [{"text": "hidden", "thought": True}, {"text": "A rollover resets the meter register."}]
        }}]}).encode())

    monkeypatch.setattr(llm, "urlopen", successful_request)
    _, knowledge, _ = demo_data
    result = answer("What is a rollover?", knowledge)
    assert result["provider"] == "Gemini"
    assert result["answer"] == "A rollover resets the meter register."
    assert len(requests) == 1
    request = requests[0]
    assert request.full_url.endswith("/gemini-3.5-flash-lite:generateContent")
    assert request.get_header("X-goog-api-key") == "synthetic-test-key"
    assert json.loads(request.data)["generationConfig"]["thinkingConfig"] == {"thinkingLevel": "MINIMAL"}
    general = answer("What does a load tap changer do on a transformer?", knowledge)
    assert general["used_llm"] and general["sources"] == ["General utility guidance"]
    assert len(requests) == 2

    def insufficient_credits(request, **_):
        raise HTTPError(request.full_url, 402, "Payment required", {}, None)

    monkeypatch.setattr(llm, "urlopen", insufficient_credits)
    assert answer("What is a rollover?", knowledge)["used_llm"] is False
    fields = {"why": "Usage rose to 744 units.", "impact": "Estimated cost is 500 rupees."}
    assert rewrite_fields(fields) == fields

    monkeypatch.setattr(llm, "generate", lambda *_: "Usage rose to 500 units.\nEstimated cost is 744 rupees.")
    assert rewrite_fields(fields) == fields
