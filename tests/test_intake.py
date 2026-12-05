"""Check cycle intake errors without labelling valid anomalies as bad input."""

import copy

import pandas as pd
import pytest

from data.generate_data import generate
from engine.intake import validate_cycle


@pytest.fixture
def cycle():
    return generate(n_accounts=100, seed=42, write_csv=False)


def check(cycle):
    return validate_cycle(cycle["customers"], cycle["meters"], cycle["readings"], "2026-11")


def test_generated_cycle_passes_and_does_not_mutate_sources(cycle):
    before = copy.deepcopy(cycle)
    counts = check(cycle)
    assert counts["expected"] == 100 and counts["missing"] == 3
    assert counts["received"] == 97
    assert (cycle["readings"]["units_consumed"] < 0).fillna(False).any()
    for table in ("customers", "meters", "readings"):
        pd.testing.assert_frame_equal(cycle[table], before[table])


def test_zero_usage_and_missing_are_distinct(cycle):
    readings = cycle["readings"]
    index = readings.index[(readings["billing_period"] == "2026-11") & readings["current_reading"].notna()][0]
    readings.loc[index, "current_reading"] = readings.loc[index, "previous_reading"]
    readings.loc[index, "units_consumed"] = 0
    counts = check(cycle)
    assert counts["zero_usage"] == 1 and counts["missing"] == 3


@pytest.mark.parametrize("fault, message", [
    ("missing_column", "missing required columns"),
    ("duplicate_meter", "unique meter_id"),
    ("duplicate_period", "unique meter_id, billing_period"),
    ("unknown_account", "unknown account"),
    ("unknown_meter", "unknown meter"),
    ("bad_period", "YYYY-MM"),
    ("bad_date", "reading_date"),
    ("wrong_month", "fall within"),
    ("bad_units", "Units must equal"),
    ("text_number", "provide numbers rather than text"),
    ("missing_expected", "expected meter row"),
    ("mismatched_account", "account IDs"),
])
def test_specific_errors_are_actionable(cycle, fault, message):
    customers, meters, readings = cycle["customers"], cycle["meters"], cycle["readings"]
    if fault == "missing_column":
        cycle["customers"] = customers.drop(columns="customer_type")
    elif fault == "duplicate_meter":
        meters.loc[1, "meter_id"] = meters.loc[0, "meter_id"]
    elif fault == "duplicate_period":
        cycle["readings"] = pd.concat([readings, readings.iloc[[0]]], ignore_index=True)
    elif fault == "unknown_account":
        meters.loc[0, "account_id"] = "ACC-UNKNOWN"
    elif fault == "unknown_meter":
        readings.loc[0, "meter_id"] = "MTR-UNKNOWN"
    elif fault == "bad_period":
        readings.loc[0, "billing_period"] = "2026-13"
    elif fault == "bad_date":
        readings.loc[0, "reading_date"] = "not-a-date"
    elif fault == "wrong_month":
        readings.loc[0, "reading_date"] = "2024-01-01"
    elif fault == "bad_units":
        readings.loc[0, "units_consumed"] += 1
    elif fault == "text_number":
        readings["units_consumed"] = readings["units_consumed"].astype(object)
        readings.loc[0, "units_consumed"] = "100"
    elif fault == "missing_expected":
        cycle["readings"] = readings.drop(index=readings.index[readings["billing_period"] == "2026-11"][0])
    elif fault == "mismatched_account":
        readings["account_id"] = readings["meter_id"].map(meters.set_index("meter_id")["account_id"])
        readings.loc[0, "account_id"] = "ACC-UNKNOWN"
    with pytest.raises(ValueError, match=message):
        check(cycle)
