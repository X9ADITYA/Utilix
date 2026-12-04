"""Create a reproducible 40-reading manual-versus-assisted challenge."""

import numpy as np
import pandas as pd


def _account_id(meter_id):
    """Map the generator's one-meter-per-account IDs to account IDs."""
    return f"ACC-{str(meter_id).rsplit('-', 1)[-1]}"


def build_challenge(readings, exceptions_df, customers, seed=7):
    """Return 40 current-cycle readings with exactly three known faults."""
    if exceptions_df.empty:
        raise ValueError("A loaded cycle with detected exceptions is required.")
    period = str(exceptions_df.iloc[0]["billing_period"])
    current = readings[readings["billing_period"] == period].copy()
    required = exceptions_df[
        ((exceptions_df["exception_type"] == "MISSING_READING"))
        | (
            (exceptions_df["exception_type"] == "NEGATIVE_CONSUMPTION")
            & (exceptions_df["subtype"] == "READING_ERROR")
        )
        | (
            (exceptions_df["exception_type"] == "ABNORMAL_SPIKE")
            & (exceptions_df["severity"] == "High")
        )
    ]
    by_type = {}
    for kind, subset in (
        ("MISSING_READING", required[required["exception_type"] == "MISSING_READING"]),
        ("NEGATIVE_CONSUMPTION", required[required["subtype"] == "READING_ERROR"]),
        (
            "ABNORMAL_SPIKE",
            required[
                (required["exception_type"] == "ABNORMAL_SPIKE")
                & (required["severity"] == "High")
            ],
        ),
    ):
        if subset.empty:
            raise ValueError(f"No {kind} available for challenge.")
        by_type[kind] = subset.iloc[0]

    fault_ids = {row["meter_id"] for row in by_type.values()}
    flagged_ids = set(exceptions_df["meter_id"])
    clean = current[~current["meter_id"].isin(flagged_ids | fault_ids)].copy()
    if len(clean) < 37:
        raise ValueError("At least 37 clean readings are required for the challenge.")
    rng = np.random.default_rng(seed)
    clean = clean.iloc[rng.choice(len(clean), size=37, replace=False)]

    rows = []
    account_types = customers.set_index("account_id")["customer_type"].to_dict()
    for kind, exception in by_type.items():
        reading = current[current["meter_id"] == exception["meter_id"]].iloc[0]
        rows.append({
            "meter_id": exception["meter_id"],
            "customer_type": exception["customer_type"],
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


def score_challenge(selected_meter_ids, challenge_df):
    """Count correct finds, false alarms, and missed faulty readings."""
    selected = set(selected_meter_ids)
    faulty = set(challenge_df.loc[challenge_df["is_faulty"], "meter_id"])
    return {
        "found": len(selected & faulty),
        "false_alarms": len(selected - faulty),
        "missed": len(faulty - selected),
    }
