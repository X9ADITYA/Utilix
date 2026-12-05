"""Deterministic synthetic events for the operations simulator.

The mission chosen by a learner is connected to a detected exception in the
same data shown in the console. Labels are for building the exercise only;
the event and case use actual detector output, not the planted label.
"""

from data.generate_data import generate
from engine.detect import detect_exceptions
from engine.intake import validate_cycle
from engine.knowledge import load_knowledge
from engine.scenario import prepare_shadow_case


MISSIONS = [
    {
        "id": "usage_spike",
        "title": "An unexpected increase",
        "event": "A new reading arrives and the system flags higher-than-usual electricity use.",
        "brief": "Investigate the reading, compare it with past use and decide what should happen before billing.",
        "exception_type": "ABNORMAL_SPIKE",
        "truth_subtype": "HIGH",
    },
    {
        "id": "missing_reading",
        "title": "The reading that never arrived",
        "event": "A meter does not send its expected reading as the billing period closes.",
        "brief": "Distinguish a missing reading from zero use and choose a reasonable follow-up.",
        "exception_type": "MISSING_READING",
        "truth_subtype": "SINGLE_MISSING",
    },
    {
        "id": "negative_reading",
        "title": "A meter reading goes backwards",
        "event": "An incoming meter register is lower than the previous reading.",
        "brief": "Investigate possible causes and decide how to keep an invalid value out of billing.",
        "exception_type": "NEGATIVE_CONSUMPTION",
        "truth_subtype": "READING_ERROR",
    },
]


def prepare_mission(mission_id, seed=42, n_accounts=500, period="2026-11"):
    """Create a synthetic cycle and return ``(data, detected, exception_id)``.

    The fixed high-use mission matches the numbers in the shadowing story.
    Other missions select from planted synthetic examples, then confirm that
    the rule engine actually detected the matching case. No session state or
    real utility data is accessed or modified.
    """
    mission = next((item for item in MISSIONS if item["id"] == mission_id), None)
    if mission is None:
        raise ValueError(f"Unknown simulator mission: {mission_id}")

    data = generate(seed=seed, n_accounts=n_accounts, current_period=period, write_csv=False)
    if mission_id == "usage_spike":
        data, meter_id = prepare_shadow_case(data, period)
    else:
        truth = data["truth"]
        matching = truth[
            (truth["billing_period"] == period)
            & (truth["true_exception"] == mission["exception_type"])
            & (truth["true_subtype"] == mission["truth_subtype"])
        ].sort_values("meter_id")
        if matching.empty:
            raise ValueError("This training cycle has no example for the selected mission.")
        meter_id = matching.iloc[0]["meter_id"]

    validate_cycle(data["customers"], data["meters"], data["readings"], period)
    detected = detect_exceptions(data["readings"], data["customers"], data["meters"], load_knowledge(), period)
    match = detected[
        (detected["meter_id"] == meter_id)
        & (detected["exception_type"] == mission["exception_type"])
        & (detected["status"] == "Pending")
    ]
    if len(match) != 1:
        raise ValueError("The selected mission was not detected as a unique pending exception.")
    return data, detected, str(match.iloc[0]["exception_id"])
