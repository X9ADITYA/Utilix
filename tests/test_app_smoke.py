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
