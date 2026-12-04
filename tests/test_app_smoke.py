"""Streamlit smoke tests for the home page and multipage screens."""

from pathlib import Path

from streamlit.testing.v1 import AppTest

import data.generate_data as generator
from engine.detect import detect_exceptions
from engine.knowledge import load_knowledge


ROOT = Path(__file__).resolve().parents[1]


def test_app_and_all_pages_open_with_and_without_a_cycle(tmp_path, monkeypatch):
    """Run each page before and after loading a synthetic billing cycle."""
    monkeypatch.setattr(generator, "DATA_DIR", tmp_path)
    data = generator.generate()
    exceptions = detect_exceptions(
        data["readings"], data["customers"], data["meters"],
        load_knowledge(), "2026-11",
    )
    paths = [ROOT / "app.py"] + sorted((ROOT / "pages").glob("*.py"))
    for path in paths:
        app = AppTest.from_file(str(path)).run(timeout=60)
        assert len(app.exception) == 0, f"{path.name}: {app.exception}"
        for key, value in (
            ("cycle_loaded", True),
            ("readings", data["readings"]),
            ("customers", data["customers"]),
            ("meters", data["meters"]),
            ("exceptions", exceptions),
            ("decision_log", []),
            ("selected_exception_id", None),
            ("challenge_state", {}),
            ("learn_state", {}),
            ("chat_history", []),
            ("learner_mode", False),
            ("use_llm", False),
        ):
            app.session_state[key] = value
        app.run(timeout=60)
        assert len(app.exception) == 0, f"{path.name} with cycle: {app.exception}"


def test_home_live_injection_adds_one_flagged_exception(tmp_path, monkeypatch):
    """Keep the live-fault Control Room action working through its UI."""
    monkeypatch.setattr(generator, "DATA_DIR", tmp_path)
    app = AppTest.from_file(str(ROOT / "app.py")).run(timeout=60)
    next(button for button in app.button if button.label == "Load cycle").click().run(
        timeout=90
    )
    assert len(app.session_state["exceptions"]) == 30
    next(
        button for button in app.button if button.label == "Inject exception"
    ).click().run(timeout=90)
    assert len(app.exception) == 0
    assert len(app.session_state["exceptions"]) == 31


def test_reset_demo_clears_loaded_cycle_without_errors(tmp_path, monkeypatch):
    """Keep Reset demo safe after a synthetic cycle has been loaded."""
    monkeypatch.setattr(generator, "DATA_DIR", tmp_path)
    app = AppTest.from_file(str(ROOT / "app.py")).run(timeout=60)
    next(button for button in app.button if button.label == "Load cycle").click().run(
        timeout=90
    )
    next(button for button in app.button if button.label == "Reset demo").click().run(
        timeout=60
    )
    assert len(app.exception) == 0
    assert app.session_state["cycle_loaded"] is False


def test_shared_sidebar_modes_update_persistent_session_values():
    """Keep shared sidebar settings in the required session-state keys."""
    app = AppTest.from_file(str(ROOT / "app.py")).run(timeout=60)
    app.toggle[0].set_value(True)
    app.toggle[1].set_value(True)
    app.run(timeout=60)
    assert app.session_state["learner_mode"] is True
    assert app.session_state["use_llm"] is True


def test_learner_mode_withholds_recommendation_until_submission(
    tmp_path, monkeypatch
):
    """Keep the live learner questions free of the recommendation before submit."""
    monkeypatch.setattr(generator, "DATA_DIR", tmp_path)
    data = generator.generate()
    exceptions = detect_exceptions(
        data["readings"], data["customers"], data["meters"],
        load_knowledge(), "2026-11",
    )
    app = AppTest.from_file(str(ROOT / "pages" / "2_Exception_Detail.py"))
    for key, value in (
        ("cycle_loaded", True),
        ("readings", data["readings"]),
        ("customers", data["customers"]),
        ("meters", data["meters"]),
        ("exceptions", exceptions),
        ("decision_log", []),
        ("selected_exception_id", "EX-0001"),
        ("learn_state", {}),
        ("learner_mode", True),
    ):
        app.session_state[key] = value
    app.run(timeout=60)
    visible_text = " ".join(
        item.value for collection in (app.markdown, app.info, app.warning, app.success)
        for item in collection
    )
    assert "Recommended:" not in visible_text
    assert "Why was" not in visible_text
    app.form_submit_button[0].click().run(timeout=60)
    assert app.session_state["learn_state"]["shadow_results"]
    revealed_text = " ".join(
        item.value for collection in (app.markdown, app.info)
        for item in collection
    )
    assert "Recommended:" in revealed_text
