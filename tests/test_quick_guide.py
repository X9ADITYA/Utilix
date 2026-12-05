"""Tests for the Knowledge page's case-review guide."""

from pathlib import Path

import pandas as pd
from streamlit.testing.v1 import AppTest

from engine.detect import detect_exceptions
from engine.knowledge import load_knowledge


ROOT = Path(__file__).resolve().parents[1]
GUIDE_TITLES = [
    "Guide 1: Missing reading",
    "Guide 2: Negative consumption",
    "Guide 3: Usage spike",
]


def test_quick_guide_content_and_worked_example():
    """Load all requested guide sections and verify the S3 rollover math."""
    knowledge = load_knowledge()
    quick_guide = knowledge["quick_guide"]
    guides = quick_guide["guides"]

    assert [guide["title"] for guide in guides] == GUIDE_TITLES
    for guide in guides:
        for key in ("trainee_sees", "check", "do_next", "billing"):
            assert guide[key]

    scenario = next(
        scenario for scenario in knowledge["scenarios"]
        if scenario["id"] == quick_guide["worked_example"]["scenario_id"]
    )
    previous = scenario["previous_reading"]
    current = scenario["current_reading"]
    register_max = knowledge["technical"]["rules"]["register_max"]
    assert (previous, current, register_max) == (99880, 95, 99999)
    assert (register_max + 1 - previous) + current == 215

    readings = pd.DataFrame([
        {
            "meter_id": "MTR-S3",
            "billing_period": "2026-10",
            "previous_reading": 99664,
            "current_reading": 99880,
            "units_consumed": 216,
        },
        {
            "meter_id": "MTR-S3",
            "billing_period": "2026-11",
            "previous_reading": previous,
            "current_reading": current,
            "units_consumed": current - previous,
        },
    ])
    customers = pd.DataFrame([{
        "account_id": "ACC-S3",
        "customer_type": "Residential",
        "zone": "Synthetic zone",
    }])
    meters = pd.DataFrame([{
        "meter_id": "MTR-S3",
        "account_id": "ACC-S3",
        "install_date": "2020-01-01",
        "register_max": register_max,
    }])
    exceptions = detect_exceptions(
        readings, customers, meters, knowledge, "2026-11"
    )
    assert exceptions.iloc[0]["corrected_units"] == 215


def test_glossary_has_all_quick_link_terms():
    """Keep all four one-click guide links represented in the glossary."""
    domain = load_knowledge()["domain_md"].lower()
    for term in ("rollover", "zero usage", "field re-read", "hold bill"):
        assert f"## {term}" in domain


def test_knowledge_page_renders_five_tabs():
    """Render the Knowledge page and preserve its required tab order."""
    app = AppTest.from_file(str(ROOT / "app.py")).run(timeout=60)
    app.switch_page("pages/8_Knowledge.py").run(timeout=60)

    assert not app.exception
    assert [tab.label for tab in app.tabs] == [
        "Quick Guide",
        "Glossary",
        "Process",
        "Data dictionary",
        "Decision rules",
    ]
