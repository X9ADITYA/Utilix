"""Inject synthetic faults into a copy of the active readings."""

import numpy as np
import pandas as pd


EXCEPTION_TYPES = (
    "MISSING_READING",
    "NEGATIVE_CONSUMPTION",
    "ABNORMAL_SPIKE",
)


def list_clean_meters(readings, exceptions_df):
    """Return current-cycle meters that are not currently flagged."""
    current_period = (
        str(readings["billing_period"].max()) if not readings.empty else None
    )
    flagged = set(exceptions_df["meter_id"]) if not exceptions_df.empty else set()
    current = readings[readings["billing_period"] == current_period]
    return sorted(
        meter_id for meter_id in current["meter_id"].unique()
        if meter_id not in flagged
    )


def inject_exception(
    readings, meters, customers, meter_id, exception_type, period, seed=1
):
    """Return a copied readings frame with one fault planted for a meter."""
    if exception_type not in EXCEPTION_TYPES:
        raise ValueError(f"Unknown exception type: {exception_type}")
    if period not in set(readings["billing_period"]):
        raise ValueError(f"Unknown billing period: {period}")
    if meter_id is None:
        current = readings[readings["billing_period"] == period]
        meter_id = None
        for candidate in current["meter_id"].unique():
            candidate_row = current[current["meter_id"] == candidate].iloc[0]
            prior = readings[
                (readings["meter_id"] == candidate)
                & (readings["billing_period"] < period)
            ]["units_consumed"].dropna().astype(float)
            units = candidate_row["units_consumed"]
            if pd.isna(units) or float(units) < 0 or prior.empty:
                continue
            average = float(prior.mean())
            spread = float(prior.std(ddof=1) or 0)
            if not (float(units) >= 100 and float(units) > max(3 * average, average + 3 * spread)):
                meter_id = candidate
                break
    if meter_id not in set(meters["meter_id"]):
        raise ValueError(f"Unknown meter: {meter_id}")
    selected = readings.index[
        (readings["meter_id"] == meter_id)
        & (readings["billing_period"] == period)
    ]
    if len(selected) != 1:
        raise ValueError("The selected meter must have one row for the requested period.")
    row_index = selected[0]
    row = readings.loc[row_index]
    previous = row["previous_reading"]
    if pd.isna(previous):
        raise ValueError("The selected reading has no previous register value.")

    updated = readings.copy(deep=True)
    if exception_type == "MISSING_READING":
        current_reading = pd.NA
    elif exception_type == "NEGATIVE_CONSUMPTION":
        current_reading = int(previous) - 30
    else:
        history = readings[
            (readings["meter_id"] == meter_id)
            & (readings["billing_period"] < period)
        ]["units_consumed"].dropna().astype(float)
        if history.empty:
            raise ValueError("The meter has no history for spike injection.")
        rng = np.random.default_rng(seed)
        average = float(history.mean())
        current_reading = int(previous) + int(round(average * rng.uniform(4.0, 6.0)))
    updated.loc[row_index, "current_reading"] = current_reading
    if "reading_source" in updated.columns:
        if pd.isna(current_reading):
            updated.loc[row_index, "reading_source"] = "Not received"
    if "reading_status" in updated.columns:
        updated.loc[row_index, "reading_status"] = "Missing" if pd.isna(current_reading) else "Received"
    updated.loc[row_index, "units_consumed"] = (
        pd.NA if pd.isna(current_reading) else int(current_reading) - int(previous)
    )
    return updated
