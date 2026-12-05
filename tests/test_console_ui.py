"""A learner can see a real detected alert in the simulated console first."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from engine.missions import MISSIONS


ROOT = Path(__file__).resolve().parents[1]


def console_app():
    app = AppTest.from_file(str(ROOT / "app.py")).run(timeout=60)
    app.switch_page("pages/9_Simulator.py").run(timeout=60)
    return app


@pytest.mark.parametrize("mission", MISSIONS, ids=lambda item: item["id"])
def test_mission_appears_as_detected_alert_before_opening_case(mission):
    app = console_app()
    assert not app.exception
    assert not any(button.label == "Open alert and investigate →" for button in app.button)
    app.radio[0].set_value(mission["id"])
    next(button for button in app.button if button.label == "Start this mission →").click().run(timeout=60)

    assert not app.exception
    assert app.session_state["sim_mission_id"] == mission["id"]
    assert app.session_state["sim_mission_phase"] == "alert"
    selected = app.session_state["selected_exception_id"]
    exceptions = app.session_state["exceptions"]
    matching = exceptions.loc[exceptions["exception_id"] == selected]
    assert len(matching) == 1
    case = matching.iloc[0]
    assert case["status"] == "Pending"
    assert case["exception_type"] == mission["exception_type"]
    visible = " ".join(element.value for element in app.markdown)
    assert mission["title"] in visible
    assert case["account_id"] in visible and case["meter_id"] in visible
    assert not any("Investigate a meter reading" in title.value for title in app.title)

    next(button for button in app.button if button.label == "Open alert and investigate →").click().run(timeout=60)
    assert not app.exception
    assert any("Investigate a meter reading" in title.value for title in app.title)
    assert app.session_state["selected_exception_id"] == selected
    assert app.session_state["learner_mode"]


def test_shadow_handoff_stops_at_matching_console_alert():
    app = AppTest.from_file(str(ROOT / "app.py")).run(timeout=60)
    app.session_state["prepare_shadow_case"] = True
    app.session_state["shadow_to_console"] = True
    app.run(timeout=60)

    assert not app.exception
    assert app.session_state["sim_mission_id"] == "usage_spike"
    assert app.session_state["sim_mission_phase"] == "alert"
    assert any(title.value == "Operations console" for title in app.title) or any(
        "Operations console" in item.value for item in app.markdown
    )
    assert not any("Investigate a meter reading" in title.value for title in app.title)
    selected = app.session_state["selected_exception_id"]
    case = app.session_state["exceptions"].set_index("exception_id").loc[selected]
    assert (case["previous_reading"], case["current_reading"], case["units_consumed"]) == (8100, 8844, 744)

    assert any(button.label == "Open alert and investigate →" for button in app.button)
