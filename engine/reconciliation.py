"""Review later synthetic actual readings against a simulated estimated bill.

This is a training comparison; no invoice, existing reading or bill is changed.
"""
import math
from datetime import datetime, timezone

from engine.billing import tariff_bill


def new_reconciliation(bill, reading, customer_type):
    """Capture a stable reference to one already simulated estimated bill."""
    if bill["exception_status"] != "Resolved (estimated)":
        raise ValueError("Only a simulated estimated bill can be reconciled.")
    if (bill["meter_id"] != reading["meter_id"] or
            bill["billing_period"] != reading["billing_period"]):
        raise ValueError("The bill and source reading do not match.")
    previous = float(reading["previous_reading"])
    estimated = float(bill["units_billed"])
    if not math.isfinite(previous) or not math.isfinite(estimated) or previous < 0 or estimated < 0:
        raise ValueError("A valid previous reading and estimated usage are required.")
    return {"account_id": bill["account_id"], "meter_id": bill["meter_id"],
            "billing_period": bill["billing_period"], "customer_type": customer_type,
            "previous_reading": previous, "estimated_units": estimated,
            "estimated_bill": float(bill["estimated_bill"]),
            "original_source": reading.get("reading_source", "Not recorded"),
            "original_status": reading.get("reading_status", "Not recorded"),
            "status": "Awaiting actual", "history": []}


def receive_actual(case, register, source, note, register_max=99999):
    """Record evidence only; a reviewer must separately approve it."""
    if case["status"] not in ("Awaiting actual", "Rejected"):
        raise ValueError("The current actual reading is already awaiting review or approved.")
    if not str(source or "").strip() or not str(note or "").strip():
        raise ValueError("Enter the reading source and an observation.")
    register = float(register)
    if not math.isfinite(register) or register < case["previous_reading"] or register > register_max:
        raise ValueError("Enter a valid register value at least as high as the previous reading. Review rollover separately.")
    actual_units = register - case["previous_reading"]
    actual_bill = tariff_bill(actual_units, case["customer_type"])
    entry = {"timestamp": datetime.now(timezone.utc).isoformat(),
             "actor": "Reading operator", "event": "Actual reading received",
             "note": str(note).strip(), "source": str(source).strip(), "register": register}
    return {**case, "status": "Awaiting review", "actual_register": register,
            "actual_source": str(source).strip(), "actual_units": actual_units,
            "usage_delta": actual_units - case["estimated_units"],
            "illustrative_actual_bill": actual_bill,
            "illustrative_bill_delta": actual_bill - case["estimated_bill"],
            "history": [*case["history"], entry]}


def review_actual(case, approved, note):
    """Record a human review without modifying past bills or source readings."""
    if case["status"] != "Awaiting review":
        raise ValueError("An actual reading must be awaiting review.")
    if not str(note or "").strip():
        raise ValueError("Give a reason for the review decision.")
    entry = {"timestamp": datetime.now(timezone.utc).isoformat(),
             "actor": "Operations reviewer", "event": "Actual approved" if approved else "Actual rejected",
             "note": str(note).strip(), "register": case["actual_register"]}
    return {**case, "status": "Approved" if approved else "Rejected", "history": [*case["history"], entry]}
