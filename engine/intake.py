"""Validate the consistency of a synthetic utility cycle before detection.

This checks data shape and arithmetic, not whether a reading is reasonable.
Negative usage and unusually high usage are valid inputs to the exception
detector, as are missing readings; this module does not repair or modify them.
"""

import math
import numbers
import re
from datetime import datetime

import numpy as np
import pandas as pd


REQUIRED_COLUMNS = {
    "customers": ("customer_id", "account_id", "customer_type", "zone", "tariff_category"),
    "meters": ("meter_id", "account_id", "meter_type", "install_date", "register_max"),
    "readings": ("meter_id", "billing_period", "reading_date", "previous_reading", "current_reading", "units_consumed"),
}


def _required_table(name, frame):
    if not isinstance(frame, pd.DataFrame):
        raise ValueError(f"{name.capitalize()} must be a table.")
    if not frame.columns.is_unique:
        raise ValueError(f"{name.capitalize()} contains duplicate column names.")
    missing = [field for field in REQUIRED_COLUMNS[name] if field not in frame.columns]
    if missing:
        raise ValueError(f"{name.capitalize()} is missing required columns: {', '.join(missing)}.")
    if frame.empty:
        raise ValueError(f"{name.capitalize()} has no rows.")


def _nonempty(frame, table, columns):
    for column in columns:
        invalid = frame[column].isna() | frame[column].astype(str).str.strip().eq("")
        if invalid.any():
            raise ValueError(f"{table} has {int(invalid.sum())} missing {column} value(s).")


def _unique(frame, table, columns):
    if frame.duplicated(list(columns), keep=False).any():
        raise ValueError(f"{table} must have unique {', '.join(columns)} values.")


def _numeric(series, table, name, allow_missing):
    # Empty strings are not a valid indication of an expected-but-missing read.
    # Use actual null values; that keeps missing distinct from a real zero.
    if series.map(lambda value: isinstance(value, (bool, np.bool_))).any():
        raise ValueError(f"{table} {name} must be numeric, not true/false.")
    if series.map(lambda value: not pd.isna(value) and not isinstance(value, numbers.Real)).any():
        raise ValueError(f"{table} {name} contains non-numeric value(s); provide numbers rather than text.")
    values = pd.to_numeric(series, errors="coerce")
    invalid = series.notna() & values.isna()
    if invalid.any():
        raise ValueError(f"{table} {name} contains {int(invalid.sum())} non-numeric value(s).")
    if not allow_missing and values.isna().any():
        raise ValueError(f"{table} {name} cannot be missing.")
    if values.dropna().map(lambda value: not math.isfinite(float(value))).any():
        raise ValueError(f"{table} {name} must contain finite numbers.")
    return values


def _period_valid(value):
    if not isinstance(value, str) or not re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])", value):
        return False
    try:
        datetime.strptime(value, "%Y-%m")
        return True
    except ValueError:
        return False


def validate_cycle(customers, meters, readings, current_period=None):
    """Validate synthetic data and return receipt counts for the selected month.

    Raises ``ValueError`` with a specific correction if data cannot be analysed.
    ``current_period`` defaults to the latest period represented.  A missing
    reading must be represented by a null register value, not an omitted meter
    row. Multiple meters on an account are allowed; each meter has one reading
    per month in this simplified simulator. No inputs are changed.
    """
    for name, frame in (("customers", customers), ("meters", meters), ("readings", readings)):
        _required_table(name, frame)
    _nonempty(customers, "Customers", REQUIRED_COLUMNS["customers"])
    _nonempty(meters, "Meters", ("meter_id", "account_id", "meter_type", "install_date"))
    _nonempty(readings, "Readings", ("meter_id", "billing_period", "reading_date"))
    _unique(customers, "Customers", ("account_id",))
    _unique(meters, "Meters", ("meter_id",))
    _unique(readings, "Readings", ("meter_id", "billing_period"))

    unknown_accounts = set(meters["account_id"]) - set(customers["account_id"])
    if unknown_accounts:
        raise ValueError(f"Meters reference {len(unknown_accounts)} unknown account ID(s), e.g. {next(iter(unknown_accounts))}.")
    unknown_meters = set(readings["meter_id"]) - set(meters["meter_id"])
    if unknown_meters:
        raise ValueError(f"Readings reference {len(unknown_meters)} unknown meter ID(s), e.g. {next(iter(unknown_meters))}.")

    if not readings["billing_period"].map(_period_valid).all():
        raise ValueError("Reading billing_period must use a valid YYYY-MM value.")
    if current_period is None:
        current_period = max(readings["billing_period"])
    if not _period_valid(current_period):
        raise ValueError("Selected billing period must use a valid YYYY-MM value.")
    dates = pd.to_datetime(readings["reading_date"], format="%Y-%m-%d", errors="coerce")
    if dates.isna().any():
        raise ValueError("Readings contain an invalid reading_date; use YYYY-MM-DD.")
    if (dates.dt.strftime("%Y-%m") != readings["billing_period"]).any():
        raise ValueError("Each reading_date must fall within its simulated billing_period.")
    if pd.to_datetime(meters["install_date"], format="%Y-%m-%d", errors="coerce").isna().any():
        raise ValueError("Meters contain an invalid install_date; use YYYY-MM-DD.")
    maximum = _numeric(meters["register_max"], "Meters", "register_max", False)
    if (maximum <= 0).any():
        raise ValueError("Meters register_max must be greater than zero.")
    previous = _numeric(readings["previous_reading"], "Readings", "previous_reading", True)
    current = _numeric(readings["current_reading"], "Readings", "current_reading", True)
    units = _numeric(readings["units_consumed"], "Readings", "units_consumed", True)
    if (previous.dropna() < 0).any() or (current.dropna() < 0).any():
        raise ValueError("Meter register values cannot be negative; negative usage is checked separately.")
    complete = previous.notna() & current.notna()
    if (complete & units.isna()).any() or ((~complete) & units.notna()).any():
        raise ValueError("Units must be present exactly when both previous and current readings are present.")
    if not np.isclose(units[complete].astype(float),
                      (current[complete] - previous[complete]).astype(float),
                      rtol=0, atol=1e-6).all():
        raise ValueError("Units must equal current reading minus previous reading before exception checks.")

    selected = readings.loc[readings["billing_period"] == current_period]
    missing_rows = set(meters["meter_id"]) - set(selected["meter_id"])
    if missing_rows:
        raise ValueError(f"Selected period {current_period} is missing {len(missing_rows)} expected meter row(s); add a row with a null current reading.")
    if "account_id" in readings.columns:
        linked_accounts = readings["meter_id"].map(meters.set_index("meter_id")["account_id"])
        if readings["account_id"].isna().any() or not readings["account_id"].equals(linked_accounts):
            raise ValueError("Reading account IDs must match the linked meter's account.")
    if "service_point_id" in readings.columns and "service_point_id" in meters.columns:
        linked_points = readings["meter_id"].map(meters.set_index("meter_id")["service_point_id"])
        if readings["service_point_id"].isna().any() or not readings["service_point_id"].equals(linked_points):
            raise ValueError("Reading service point IDs must match the linked meter's service point.")
    missing_values = selected["current_reading"].isna()
    zeros = selected["units_consumed"].eq(0).fillna(False)
    return {"billing_period": current_period, "expected": len(meters), "received": int((~missing_values).sum()),
            "missing": int(missing_values.sum()), "zero_usage": int(zeros.sum())}
