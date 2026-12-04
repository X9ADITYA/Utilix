"""Create a reproducible 40-reading manual-versus-assisted challenge."""

import numpy as np
import pandas as pd


def _account_id(meter_id):
    """Map the generator's one-meter-per-account IDs to account IDs."""
    return f"ACC-{str(meter_id).rsplit('-', 1)[-1]}"


def build_challenge(readings, truth, customers, seed=7):
    """Sample 40 readings with three faults from the generator's independent labels."""
    if truth.empty:
        raise ValueError("A loaded cycle with ground-truth labels is required.")
    period = str(truth.iloc[0]["billing_period"])
    current = readings[readings["billing_period"] == period].copy()
    labels = truth[truth["billing_period"] == period]
    rng = np.random.default_rng(seed)
    by_type = {}
    for kind, subtype in (
        ("MISSING_READING", None),
        ("NEGATIVE_CONSUMPTION", "READING_ERROR"),
        ("ABNORMAL_SPIKE", "HIGH"),
    ):
        subset = labels[labels["true_exception"] == kind]
        if subtype is not None:
            subset = subset[subset["true_subtype"] == subtype]
        if subset.empty:
            raise ValueError(f"No {kind} available for challenge.")
        by_type[kind] = subset.iloc[rng.integers(len(subset))]

    clean_ids = labels.loc[labels["true_exception"] == "NONE", "meter_id"]
    clean = current[current["meter_id"].isin(clean_ids)]
    if len(clean) < 37:
        raise ValueError("At least 37 clean readings are required for the challenge.")
    clean = clean.iloc[rng.choice(len(clean), size=37, replace=False)]

    rows = []
    account_types = customers.set_index("account_id")["customer_type"].to_dict()
    for kind, exception in by_type.items():
        reading = current[current["meter_id"] == exception["meter_id"]].iloc[0]
        rows.append({
            "meter_id": exception["meter_id"],
            "customer_type": account_types[_account_id(reading["meter_id"])],
            "previous_reading": reading["previous_reading"],
            "current_reading": reading["current_reading"],
            "units_consumed": reading["units_consumed"],
            "is_faulty": True,
            "exception_type": kind,
        })
    for reading in clean.itertuples(index=False):
        account = _account_id(reading.meter_id)
        rows.append({
            "meter_id": reading.meter_id,
            "customer_type": account_types[account],
            "previous_reading": reading.previous_reading,
            "current_reading": reading.current_reading,
            "units_consumed": reading.units_consumed,
            "is_faulty": False,
            "exception_type": None,
        })
    rng.shuffle(rows)
    return pd.DataFrame(rows)


def detector_flags(challenge_df, detected):
    """Return only detector output corresponding to the selected readings."""
    return (
        detected.loc[detected["meter_id"].isin(challenge_df["meter_id"])]
        .set_index("meter_id")["exception_type"]
        .to_dict()
    )


def score_challenge(selected_meter_ids, challenge_df):
    """Count correct finds, false alarms, and missed faulty readings."""
    selected = set(selected_meter_ids)
    faulty = set(challenge_df.loc[challenge_df["is_faulty"], "meter_id"])
    return {
        "found": len(selected & faulty),
        "false_alarms": len(selected - faulty),
        "missed": len(faulty - selected),
    }
