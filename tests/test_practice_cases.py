"""Practical knowledge and fresh cases should stay usable without a live cycle."""

from pathlib import Path

from streamlit.testing.v1 import AppTest

from engine.knowledge import load_knowledge
from engine.practice_context import CONTEXT, TRANSFER

ROOT = Path(__file__).resolve().parents[1]


def test_every_scenario_has_evidence_impact_and_fresh_transfer():
    scenarios = load_knowledge()["scenarios"]
    assert all(item["id"] in CONTEXT for item in scenarios)
    assert all(item["correct"]["exception_type"] in TRANSFER for item in scenarios)
    assert "180" in TRANSFER["NEGATIVE_CONSUMPTION"]["feedback"]


def test_practice_case_shows_consequences_and_accepts_transfer_answer():
    app = AppTest.from_file(str(ROOT / "app.py")).run(timeout=60)
    app.switch_page("pages/5_Learning_Mode.py").run(timeout=60)
    next(button for button in app.button if button.label == "Check my answer").click().run(timeout=60)
    assert not app.exception
    assert any("Why this matters" in item.value for item in app.markdown)
    app.radio[0].set_value("Check meter communications and arrange an appropriate follow-up")
    next(button for button in app.button if button.label == "Review this decision").click().run(timeout=60)
    assert any("fits the information" in item.value for item in app.success)
    assert not app.exception
