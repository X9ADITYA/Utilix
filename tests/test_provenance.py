"""Keep synthetic service-point links and reading provenance consistent."""

import pandas as pd

from data.generate_data import generate
from engine.decisions import (approve_field_reread, create_field_order,
                              dispatch_field_order, record_field_reread)
from engine.scenario import prepare_shadow_case
from engine.simulation import inject_exception


def test_generated_service_points_and_missing_source_are_consistent():
    data = generate(n_accounts=100, write_csv=False)
    customers = data["customers"].set_index("account_id")
    service_points = data["service_points"].set_index("service_point_id")
    meters = data["meters"].set_index("meter_id")
    assert len(service_points) == len(customers) == len(meters) == 100
    for meter_id, meter in meters.iterrows():
        point = meter["service_point_id"]
        assert service_points.loc[point, "account_id"] == meter["account_id"]
        assert customers.loc[meter["account_id"], "service_point_id"] == point
        assert data["readings"].loc[data["readings"]["meter_id"] == meter_id, "service_point_id"].eq(point).all()
    readings = data["readings"]
    missing = readings["current_reading"].isna()
    assert readings.loc[missing, "reading_status"].eq("Missing").all()
    assert readings.loc[missing, "reading_source"].eq("Not received").all()
    assert readings.loc[~missing, "reading_status"].eq("Received").all()


def test_injection_and_shadow_update_reading_provenance():
    data = generate(n_accounts=100, write_csv=False)
    period = "2026-11"
    clean_id = data["truth"].loc[data["truth"]["true_exception"] == "NONE", "meter_id"].iloc[0]
    injected = inject_exception(data["readings"], data["meters"], data["customers"], clean_id, "MISSING_READING", period)
    row = injected[(injected["meter_id"] == clean_id) & (injected["billing_period"] == period)].iloc[0]
    assert pd.isna(row["current_reading"])
    assert (row["reading_source"], row["reading_status"]) == ("Not received", "Missing")
    shadow, shadow_id = prepare_shadow_case(data, period)
    row = shadow["readings"][(shadow["readings"]["meter_id"] == shadow_id) & (shadow["readings"]["billing_period"] == period)].iloc[0]
    assert (row["reading_source"], row["reading_status"]) == ("Smart meter", "Received")


def test_approved_field_reading_keeps_original_provenance():
    exception = pd.DataFrame([{"exception_id": "E1", "meter_id": "M1", "billing_period": "2026-11", "status": "Held", "previous_reading": 100, "current_reading": 500, "units_consumed": 400}])
    readings = pd.DataFrame([{"meter_id": "M1", "billing_period": "2026-11", "current_reading": 500, "units_consumed": 400, "reading_source": "Smart meter", "reading_status": "Received"}])
    requested = create_field_order(exception, "E1", "Verify meter display")
    dispatched = dispatch_field_order(requested, "E1", "Technician")
    returned = record_field_reread(dispatched, "E1", 210, "Display confirmed")
    approved, updated = approve_field_reread(returned, readings, "E1", "Verified")
    assert approved.iloc[0]["original_reading_source"] == "Smart meter"
    assert approved.iloc[0]["original_reading_status"] == "Received"
    assert (updated.iloc[0]["reading_source"], updated.iloc[0]["reading_status"]) == ("Field re-read", "Human approved")
    assert readings.iloc[0]["current_reading"] == 500
