"""Verify a field result cannot become billable without a human approval."""

import pandas as pd
import pytest

from engine.decisions import (approve_field_reread, record_field_reread, supervisor_decision,
                              create_field_order, dispatch_field_order, reject_field_reread, log_event)


def sample():
    exceptions = pd.DataFrame([{
        "exception_id": "E1", "meter_id": "M1", "billing_period": "2026-11",
        "status": "Held", "previous_reading": 100, "current_reading": 500,
        "units_consumed": 400, "avg_units": 100,
    }])
    readings = pd.DataFrame([{
        "meter_id": "M1", "billing_period": "2026-11", "current_reading": 500,
        "units_consumed": 400,
    }])
    return exceptions, readings


def test_reread_is_evidence_until_explicitly_approved():
    exceptions, readings = sample()
    with pytest.raises(ValueError, match="Dispatch"):
        record_field_reread(exceptions, "E1", 210, "Meter checked")
    with pytest.raises(ValueError, match="why"):
        create_field_order(exceptions, "E1", "")
    exceptions = create_field_order(exceptions, "E1", "Verify meter display")
    assert exceptions.iloc[0]["work_order_status"] == "Requested"
    with pytest.raises(ValueError, match="technician"):
        dispatch_field_order(exceptions, "E1", "")
    exceptions = dispatch_field_order(exceptions, "E1", "Tech A")
    with pytest.raises(ValueError, match="observation"):
        record_field_reread(exceptions, "E1", 210, "")
    with pytest.raises(ValueError, match="register value"):
        record_field_reread(exceptions, "E1", 50, "Meter checked")
    recorded = record_field_reread(exceptions, "E1", 210, "Meter checked")
    assert recorded.iloc[0]["status"] == "Held"
    assert recorded.iloc[0]["current_reading"] == 500
    assert readings.iloc[0]["current_reading"] == 500
    with pytest.raises(ValueError, match="why"):
        approve_field_reread(recorded, readings, "E1", "")
    approved, amended = approve_field_reread(recorded, readings, "E1", "Reading verified")
    assert approved.iloc[0]["status"] == "Resolved"
    assert approved.iloc[0]["original_current_reading"] == 500
    assert amended.iloc[0]["current_reading"] == 210
    assert amended.iloc[0]["units_consumed"] == 110
    assert readings.iloc[0]["current_reading"] == 500


def test_rejected_result_returns_to_dispatch_and_preserves_evidence():
    exceptions, readings = sample()
    exceptions = create_field_order(exceptions, "E1", "Read unclear")
    exceptions = dispatch_field_order(exceptions, "E1", "Tech A")
    exceptions = record_field_reread(exceptions, "E1", 210, "Display unclear")
    with pytest.raises(ValueError, match="why"):
        reject_field_reread(exceptions, "E1", "")
    rejected = reject_field_reread(exceptions, "E1", "Need clearer evidence")
    assert rejected.iloc[0]["work_order_status"] == "Requested"
    assert rejected.iloc[0]["rejected_field_reading"] == 210
    assert rejected.iloc[0]["status"] == "Held"
    with pytest.raises(ValueError, match="field result"):
        approve_field_reread(rejected, readings, "E1", "approve")
    rejected = dispatch_field_order(rejected, "E1", "Tech B")
    rejected = record_field_reread(rejected, "E1", 220, "Photo verified")
    approved, amended = approve_field_reread(rejected, readings, "E1", "Photo matches")
    assert amended.iloc[0]["current_reading"] == 220
    assert approved.iloc[0]["work_order_status"] == "Completed"


def test_log_event_requires_and_retains_actor_and_reason():
    with pytest.raises(ValueError, match="actor"):
        log_event([], "E1", "Dispatched", "DISPATCH", "Assigned", "")
    log = log_event([], "E1", "Dispatched", "DISPATCH", "Assigned to Tech A", "Dispatcher")
    assert log[0]["actor"] == "Dispatcher"
    assert log[0]["note"] == "Assigned to Tech A"


def test_supervisor_treatment_requires_evidence_and_valid_values():
    exceptions, _ = sample()
    exceptions.loc[0, "status"] = "Escalated"
    exceptions.loc[0, "units_consumed"] = -5
    with pytest.raises(ValueError, match="reason"):
        supervisor_decision(exceptions, "E1", "ESTIMATE", "")
    with pytest.raises(ValueError, match="non-negative"):
        supervisor_decision(exceptions, "E1", "RELEASE", "Verified")
    result = supervisor_decision(exceptions, "E1", "ESTIMATE", "Use the historical average")
    assert result.iloc[0]["status"] == "Resolved"
    assert result.iloc[0]["bill_treatment"] == "ESTIMATE"
    held = supervisor_decision(exceptions, "E1", "HOLD", "Need more evidence")
    assert held.iloc[0]["status"] == "Held"
