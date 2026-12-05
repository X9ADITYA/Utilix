"""The local coach never requires a hosted key and validates student input."""
import pytest
import coach_api


def test_coach_falls_back_to_local_knowledge(monkeypatch):
    monkeypatch.setattr(coach_api, "configured_provider", lambda: None)
    result = coach_api.coach_reply("Why might electricity use increase?")
    assert result["answer"]
    assert result["provider"] == "local knowledge"
    assert result["used_llm"] is False
    reading = coach_api.coach_reply("What is a meter reading?")
    assert "total shown" in reading["answer"] and "8,100" in reading["answer"]
    missing = coach_api.coach_reply("What is a missing reading?", "missing_reading")
    assert "not arrived" in missing["answer"] and "8,844" not in missing["answer"]
    average = coach_api.coach_reply("Why does the average matter?", "missing_reading")
    assert "195" in average["answer"] and "744" not in average["answer"]


def test_coach_rejects_empty_or_oversized_questions():
    for invalid in (None, "  ", "x" * 601):
        with pytest.raises(ValueError):
            coach_api.coach_reply(invalid)


def test_coach_reports_actual_hosted_provider(monkeypatch):
    monkeypatch.setattr(coach_api, "configured_provider", lambda: "Runware")
    monkeypatch.setattr(coach_api, "generate", lambda *args, **kwargs: "Check the history first.")
    monkeypatch.setattr(coach_api, "last_provider", lambda: "Runware")
    result = coach_api.coach_reply("What should I check?")
    assert result["answer"] == "Check the history first." and result["provider"] == "Runware" and result["used_llm"] is True
    assert {item["target"] for item in result["actions"]} >= {"current", "average", "chart"}


def test_assessment_feedback_is_grounded_and_transparent_offline(monkeypatch):
    monkeypatch.setattr(coach_api, "configured_provider", lambda: None)
    accepted = coach_api.assessment_feedback("The field check supports it.", "accept")
    assert "verified reading" in accepted["answer"] and not accepted["used_llm"]
    written = coach_api.assessment_feedback("I would investigate.", "written")
    assert "not graded" in written["answer"]
    with pytest.raises(ValueError):
        coach_api.assessment_feedback("reason", "made-up-choice")
    missing = coach_api.assessment_feedback("Check the communication link.", "reread", "missing_reading")
    assert "missing" in missing["answer"].lower() and not missing["used_llm"]
    zero = coach_api.assessment_feedback("There is no reading.", "zero", "missing_reading")
    assert "zero" in zero["answer"].lower()


def test_failed_hosted_call_is_not_retried_or_mislabelled(monkeypatch):
    import engine.llm
    calls = []
    monkeypatch.setattr(coach_api, "configured_provider", lambda: "Runware")
    monkeypatch.setattr(coach_api, "generate", lambda *a, **kw: calls.append("first") or None)
    monkeypatch.setattr(engine.llm, "generate", lambda *a, **kw: calls.append("unexpected") or "hosted")
    result = coach_api.coach_reply("Explain why meter data is validated")
    assert calls == ["first"]
    assert result["provider"] == "local knowledge" and result["used_llm"] is False


def test_coach_screen_context_tracks_missing_scenario(monkeypatch):
    monkeypatch.setattr(coach_api, "configured_provider", lambda: None)
    result = coach_api.coach_reply("What is this?", "missing_reading", context={"tab": "exceptions", "target": "current", "stage": 2, "mode": "guided"})
    assert "not arrived" in result["answer"]
    assert "8,844" not in result["answer"]
    with pytest.raises(ValueError):
        coach_api.coach_reply("Explain", context={"tab": "invented"})


def test_hosted_coach_receives_screen_and_followup(monkeypatch):
    captured = {}
    monkeypatch.setattr(coach_api, "configured_provider", lambda: "test")
    def fake_generate(system, prompt, **kwargs):
        captured["prompt"] = prompt
        return "A response"
    monkeypatch.setattr(coach_api, "generate", fake_generate)
    monkeypatch.setattr(coach_api, "last_provider", lambda: "test")
    coach_api.coach_reply("Why?", context={"tab": "readings", "target": "average"}, history=[{"role": "user", "content": "What is an average?"}])
    assert "readings" in captured["prompt"] and "average" in captured["prompt"]
    assert "What is an average?" in captured["prompt"]


def test_knowledge_coach_uses_selected_repository_topic(monkeypatch):
    monkeypatch.setattr(coach_api, "configured_provider", lambda: None)
    result = coach_api.knowledge_reply("Explain this topic", {"topic": "missing_zero"})
    assert "Missing" in result["answer"]
    assert "zero" in result["answer"].lower()
    with pytest.raises(ValueError):
        coach_api.knowledge_reply("Explain this topic", {"topic": "not-a-topic"})


def test_interactive_case_actions_are_grounded_in_scenario(monkeypatch):
    monkeypatch.setattr(coach_api, "configured_provider", lambda: None)
    high = coach_api.coach_reply("Does high consumption mean theft?", "usage_spike")
    assert "does not by itself mean theft" in high["answer"]
    assert [item["target"] for item in high["actions"]] == ["current", "previous", "average", "chart"]
    missing = coach_api.coach_reply("What should I check for a missing reading?", "missing_reading")
    assert "195" in missing["answer"] and "744" not in missing["answer"]
    assert [item["target"] for item in missing["actions"]] == ["current", "average", "status"]


def test_feedback_responds_to_explanation_without_claiming_full_understanding(monkeypatch):
    monkeypatch.setattr(coach_api, "configured_provider", lambda: None)
    network = coach_api.assessment_feedback("The communication network may have failed", "zero", "missing_reading")
    theft = coach_api.assessment_feedback("This proves theft", "zero", "missing_reading")
    assert "communications" in network["answer"]
    assert "mentioned theft" in theft["answer"]
    assert network["answer"] != theft["answer"]
    assert "does not understand or grade" in network["answer"]
    guided = coach_api.assessment_feedback("I would compare the previous reading", "change", "investigate_spike")
    assert "historical information" in guided["answer"] and "without confirming" in guided["answer"]


def test_hosted_feedback_receives_written_reason_and_unverified_case(monkeypatch):
    calls = []
    monkeypatch.setattr(coach_api, "configured_provider", lambda: "Runware")
    monkeypatch.setattr(coach_api, "last_provider", lambda: "Runware")
    monkeypatch.setattr(coach_api, "generate", lambda system, prompt, **kw: calls.append(prompt) or "Review the reason.")
    result = coach_api.assessment_feedback("The customer installed equipment", "theft", "investigate_spike")
    assert "The customer installed equipment" in calls[0]
    assert "cause has not been verified" in calls[0]
    assert result["used_llm"] is True


def test_field_result_only_available_after_guided_reveal(monkeypatch):
    prompts = []
    monkeypatch.setattr(coach_api, "configured_provider", lambda: "test")
    monkeypatch.setattr(coach_api, "generate", lambda system, prompt, **kw: prompts.append(prompt) or "answer")
    monkeypatch.setattr(coach_api, "last_provider", lambda: "test")
    for context in ({"mode": "guided", "stage": 3, "fieldVerified": False}, {"mode": "guided", "stage": 2, "fieldVerified": True}, {"mode": "sandbox", "stage": 3, "fieldVerified": True}):
        coach_api.coach_reply("What is known?", context=context)
        assert "newly installed equipment" not in prompts[-1]
    coach_api.coach_reply("What is known?", context={"mode": "guided", "stage": 3, "fieldVerified": True})
    assert "newly installed equipment" in prompts[-1]
    assert "re-read confirms the 8,844" in prompts[-1]
    monkeypatch.setattr(coach_api, "configured_provider", lambda: None)
    result = coach_api.coach_reply("Why is usage high?", context={"mode": "guided", "stage": 3, "fieldVerified": True})
    assert "newly installed equipment" in result["answer"]
    assert "cause is not yet known" not in result["answer"]
