"""Focused tests for the Utilix exception-to-billing workflow."""

import re

import pandas as pd
import pytest

import data.generate_data as generator
from engine.billing import build_billing_run, can_release, tariff_bill
from engine.challenge import build_challenge, score_challenge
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


def test_decision_transitions_and_log_shape(demo_data):
    """Exercise accept, reject, hold, re-read, and supervisor transitions."""
    _, knowledge, exceptions = demo_data
    pending = exceptions.copy()
    log = []
    assert can_release(pending)[0] is False
    rollover_id = pending.loc[
        pending["subtype"] == "POSSIBLE_ROLLOVER", "exception_id"
    ].iloc[0]
    pending, log = apply_decision(
        pending, log, rollover_id, "Accept", None, "", knowledge
    )
    assert pending.set_index("exception_id").loc[rollover_id, "status"] == "Resolved"
    assert set(log[0]) == {
        "timestamp", "exception_id", "ai_recommended_action_id",
        "human_decision", "chosen_action_id", "note",
    }

    missing_id = pending.loc[
        pending["exception_type"] == "MISSING_READING", "exception_id"
    ].iloc[0]
    pending, log = apply_decision(
        pending, log, missing_id, "Accept", None, "", knowledge
    )
    assert pending.set_index("exception_id").loc[missing_id, "status"] == "Held"
    pending = mark_reread_done(pending, missing_id)
    assert pending.set_index("exception_id").loc[missing_id, "status"] == "Resolved"

    rejected_id = pending.loc[
        pending["status"] == "Pending", "exception_id"
    ].iloc[0]
    with pytest.raises(ValueError, match="reason"):
        apply_decision(pending, log, rejected_id, "Reject", None, "", knowledge)
    pending, log = apply_decision(
        pending, log, rejected_id, "Reject", None, "Needs supervisor review", knowledge
    )
    assert pending.set_index("exception_id").loc[rejected_id, "status"] == "Escalated"
    pending = supervisor_decision(pending, rejected_id)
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


def test_challenge_scoring_and_learning_scoring(demo_data):
    """Build the required challenge size and validate learning score levels."""
    data, knowledge, exceptions = demo_data
    challenge = build_challenge(data["readings"], exceptions, data["customers"])
    assert len(challenge) == 40
    assert int(challenge["is_faulty"].sum()) == 3
    faulty = challenge.loc[challenge["is_faulty"], "meter_id"].tolist()
    assert score_challenge(faulty[:2] + [challenge.iloc[0]["meter_id"]], challenge)["found"] >= 2
    scenario = knowledge["scenarios"][0]
    seasonal = knowledge["scenarios"][-1]
    assert seasonal["history"][0] == 2390
    assert sum(seasonal["history"]) / 12 == 780
    assert seasonal["current_reading"] - seasonal["previous_reading"] == 2480
    result = score_scenario(scenario["correct"], scenario)
    assert result == {"points": 3, "max_points": 3, "feedback": [
        "Exception type: correct.", "Likely cause: correct.", "Best action: correct."
    ]}
    assert summarise([{"points": 10, "max_points": 21}])["level"] == "Beginner"
    assert summarise([{"points": 14, "max_points": 21}])["level"] == "Practitioner"
    assert summarise([{"points": 17, "max_points": 21}])["level"] == "Ready"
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


def test_copilot_retrieval_and_offline_fallback(demo_data, monkeypatch):
    """Answer from local sources and rank the rollover glossary entry first."""
    _, knowledge, _ = demo_data
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    index = build_index(knowledge)
    results = retrieve("what is a rollover", index, k=4)
    assert results[0]["text"].startswith("## Rollover")
    result = answer("What is a rollover?", knowledge)
    assert result["answer"]
    assert result["sources"]
    unknown = answer("Who won the cricket match?", knowledge)
    assert unknown["answer"] == "I don't have that in the Utilix knowledge base."


def test_llm_fallback_and_rewrite_number_guard(monkeypatch):
    """Keep local output when no key exists or a rewrite changes a number."""
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    assert generate_llm("system", "prompt") is None
    monkeypatch.setenv("OPENAI_API_KEY", "synthetic-test-key")
    monkeypatch.setattr("engine.llm.generate", lambda *args, **kwargs: "There are 18,601 units.")
    assert rewrite_with_llm("There are 18,600 units.") == "There are 18,600 units."
