"""Estimated bills are only compared with later reviewed actual evidence."""
import pytest

from engine.billing import tariff_bill
from engine.reconciliation import new_reconciliation, receive_actual, review_actual


def scenario():
    bill = {"exception_status": "Resolved (estimated)", "meter_id": "M1",
            "account_id": "A1", "billing_period": "2026-11", "units_billed": 100,
            "estimated_bill": tariff_bill(100, "Residential")}
    reading = {"meter_id": "M1", "billing_period": "2026-11", "previous_reading": 1000,
               "current_reading": None, "reading_source": "Not received", "reading_status": "Missing"}
    return bill, reading


def test_reconciliation_needs_review_and_leaves_source_and_bill_unchanged():
    bill, reading = scenario()
    case = new_reconciliation(bill, reading, "Residential")
    with pytest.raises(ValueError, match="source"):
        receive_actual(case, 1120, "", "Verified")
    with pytest.raises(ValueError, match="register"):
        receive_actual(case, 900, "Field", "Verified")
    received = receive_actual(case, 1120, "Field re-read", "Display checked")
    assert case["status"] == "Awaiting actual"
    assert received["status"] == "Awaiting review"
    assert received["actual_units"] == 120
    assert received["usage_delta"] == 20
    assert received["illustrative_bill_delta"] == pytest.approx(tariff_bill(120, "Residential") - bill["estimated_bill"])
    with pytest.raises(ValueError, match="reason"):
        review_actual(received, True, "")
    approved = review_actual(received, True, "Display confirmed")
    assert approved["status"] == "Approved"
    assert [item["actor"] for item in approved["history"]] == ["Reading operator", "Operations reviewer"]
    assert reading["current_reading"] is None
    assert bill["units_billed"] == 100
    with pytest.raises(ValueError, match="awaiting review"):
        review_actual(approved, True, "Again")


def test_reject_and_replace_actual_and_negative_delta():
    bill, reading = scenario()
    case = receive_actual(new_reconciliation(bill, reading, "Residential"), 1120, "Field", "Read")
    case = review_actual(case, False, "Photo unclear")
    case = receive_actual(case, 1080, "Field", "New photo")
    assert case["usage_delta"] == -20
    assert case["illustrative_bill_delta"] < 0
    assert len(case["history"]) == 3


def test_only_matching_estimated_bills_can_be_reviewed():
    bill, reading = scenario()
    with pytest.raises(ValueError, match="match"):
        new_reconciliation({**bill, "meter_id": "OTHER"}, reading, "Residential")
    with pytest.raises(ValueError, match="estimated"):
        new_reconciliation({**bill, "exception_status": "Clean"}, reading, "Residential")
