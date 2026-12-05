"""Simulated tariff calculations and the validated-data billing gate."""

import pandas as pd

from engine.knowledge import load_knowledge


def tariff_bill(units, customer_type):
    """Calculate a simulated bill from the local tariff knowledge."""
    if customer_type not in ("Residential", "Commercial"):
        raise ValueError(f"Unknown customer type: {customer_type}")
    usage = max(0.0, float(units))
    tariff = load_knowledge()["technical"]["tariffs"][customer_type]
    bill = float(tariff["fixed_charge"])
    for slab in tariff["slabs"]:
        lower = float(slab["from"])
        upper = float(slab["to"]) if slab["to"] is not None else float("inf")
        billed_units = max(0.0, min(usage, upper) - lower + 1)
        bill += billed_units * float(slab["rate"])
    return float(bill)


def can_release(exceptions_df):
    """Return whether no unresolved exception is still pending."""
    pending = int((exceptions_df["status"] == "Pending").sum()) if not exceptions_df.empty else 0
    if pending:
        noun = "exception is" if pending == 1 else "exceptions are"
        return False, f"{pending} {noun} still pending."
    return True, "All exceptions have been reviewed. Validated data can be released."


def build_billing_run(readings, exceptions_df, customers, current_period):
    """Build billable and excluded rows without billing invalid units."""
    current = readings[readings["billing_period"] == current_period].copy()
    customers_by_account = customers.set_index("account_id")
    exceptions_by_meter = (
        exceptions_df.set_index("meter_id").to_dict("index")
        if not exceptions_df.empty else {}
    )
    billable_rows = []
    excluded_rows = []
    meter_to_account = {
        meter_id: row["account_id"]
        for meter_id, row in exceptions_by_meter.items()
    }
    for reading in current.itertuples(index=False):
        match = exceptions_by_meter.get(reading.meter_id)
        account = match["account_id"] if match is not None else meter_to_account.get(reading.meter_id)
        if account is None:
            meter_number = str(reading.meter_id).rsplit("-", 1)[-1]
            account = f"ACC-{meter_number}"
        customer_type = customers_by_account.loc[
            account, "customer_type"
        ]
        if match is None:
            units = reading.units_consumed
            if pd.isna(units) or float(units) < 0:
                excluded_rows.append({
                    "account_id": account,
                    "meter_id": reading.meter_id,
                    "billing_period": current_period,
                    "reason": "Reading is missing or negative and is not billable.",
                })
                continue
            units = float(units)
            status = "Clean"
        else:
            account = match["account_id"]
            customer_type = match["customer_type"]
            status = match["status"]
            if status not in ("Resolved",):
                reason = {
                    "Pending": "Exception is still pending review.",
                    "Held": "Bill is held for follow-up.",
                    "Escalated": "Exception is escalated for review.",
                }.get(status, "Exception is not validated.")
                excluded_rows.append({
                    "account_id": account,
                    "meter_id": reading.meter_id,
                    "billing_period": current_period,
                    "reason": reason,
                })
                continue
            treatment = match.get("bill_treatment")
            if treatment == "ESTIMATE":
                units = match["avg_units"]
                status = "Resolved (estimated)"
            elif not pd.isna(reading.units_consumed) and float(reading.units_consumed) >= 0:
                units = float(reading.units_consumed)
                status = "Resolved"
            elif match["subtype"] == "POSSIBLE_ROLLOVER":
                units = match["corrected_units"]
                status = "Resolved"
            else:
                units = match["avg_units"]
                status = "Resolved (estimated)"
        billable_rows.append({
            "account_id": account,
            "meter_id": reading.meter_id,
            "billing_period": current_period,
            "units_billed": float(units),
            "estimated_bill": tariff_bill(units, customer_type),
            "exception_status": status,
        })

    return (
        pd.DataFrame(
            billable_rows,
            columns=[
                "account_id", "meter_id", "billing_period", "units_billed",
                "estimated_bill", "exception_status",
            ],
        ),
        pd.DataFrame(
            excluded_rows,
            columns=["account_id", "meter_id", "billing_period", "reason"],
        ),
    )
