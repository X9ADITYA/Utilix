"""Regression checks for the shadowing and transfer-learning journey."""

from pathlib import Path

from streamlit.testing.v1 import AppTest

import engine.shadow_coach as coach


ROOT = Path(__file__).resolve().parents[1]


def test_shadowing_branches_and_offers_contrasting_transfer_case():
    app = AppTest.from_file(str(ROOT / "app.py")).run(timeout=60)
    app.switch_page("pages/0_Explore_Roles.py").run(timeout=60)
    for label in ("Next: investigate the flag →", "Next: decide what to do →"):
        next(button for button in app.button if button.label == label).click().run(timeout=60)
    app.radio[0].set_value("Request a re-read and hold this account for verification")
    app.text_area[0].set_value("Verify the reading before billing.")
    next(button for button in app.button if button.label == "See the outcome").click().run(timeout=60)
    assert any("verification" in item.value.lower() for item in app.success)
    app.radio[0].set_value("Accept the verified reading for billing, recording the evidence")
    next(button for button in app.button if button.label == "Review my decision").click().run(timeout=60)
    assert any("support accepting" in item.value for item in app.success)
    assert not app.exception


def test_coach_sends_case_context_and_does_not_grade_empty_answer(monkeypatch):
    calls = []
    monkeypatch.setattr(coach, "generate", lambda *args, **kwargs: calls.append(args) or "Consider the evidence.")
    assert coach.coach_reflection("Hold", "  ") is None
    assert not calls
    assert coach.coach_reflection("Hold", "Check the reading") == "Consider the evidence."
    assert "8844" in calls[0][1] and "Check the reading" in calls[0][1]


def test_shadowing_accepts_written_answer_without_a_multiple_choice():
    app = AppTest.from_file(str(ROOT / "app.py")).run(timeout=60)
    app.switch_page("pages/0_Explore_Roles.py").run(timeout=60)
    for label in ("Next: investigate the flag →", "Next: decide what to do →"):
        next(button for button in app.button if button.label == label).click().run(timeout=60)
    app.text_area[0].set_value("I would hold the account and request verification.")
    next(button for button in app.button if button.label == "See the outcome").click().run(timeout=60)
    assert app.session_state["role_shadow"]["action"] == "Written response"
    assert not app.exception
