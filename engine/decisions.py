"""Apply auditable human decisions to exception records."""

from datetime import datetime, timezone
import math
import pandas as pd


def _find_exception(exceptions_df, exception_id):
    """Return the unique row index for an exception identifier."""
    matches = exceptions_df.index[exceptions_df["exception_id"] == exception_id]
    if len(matches) != 1:
        raise ValueError(f"Unknown exception: {exception_id}")
    return matches[0]


def _actions_for(row, knowledge):
    """Return the actions allowed for this exception subtype."""
    exception = knowledge["decision"]["exception_types"][row["exception_type"]]
    return exception.get("subtypes", {}).get(row["subtype"], exception.get("default", {})).get(
        "actions", []
    )


def apply_decision(
    exceptions_df, log, exception_id, decision, chosen_action_id, note, knowledge, actor="Operations reviewer"
):
    """Return copied exception and log objects with one human choice applied."""
    if decision not in ("Accept", "Edit", "Reject"):
        raise ValueError("decision must be Accept, Edit, or Reject.")
    if not str(note or "").strip() or not str(actor or "").strip():
        raise ValueError("A reason and actor are required for every decision.")
    index = _find_exception(exceptions_df, exception_id)
    row = exceptions_df.loc[index]
    if row["status"] != "Pending":
        raise ValueError("Only pending exceptions can receive a new decision.")
    actions = _actions_for(row, knowledge)
    recommended = next((action for action in actions if action.get("recommended")), None)
    if recommended is None:
        raise ValueError("The exception has no recommended action.")

    if decision == "Reject":
        if not str(note or "").strip():
            raise ValueError("A reason is required to reject the recommendation.")
        final_action_id = chosen_action_id
        new_status = "Escalated"
    else:
        final_action_id = recommended["id"] if decision == "Accept" else chosen_action_id
        selected = next((action for action in actions if action["id"] == final_action_id), None)
        if selected is None:
            raise ValueError("Choose an action available for this exception.")
        new_status = "Resolved" if selected["bill_treatment"] in ("RELEASE", "ESTIMATE") else "Held"

    updated = exceptions_df.copy(deep=True)
    updated.loc[index, "status"] = new_status
    updated.loc[index, "bill_treatment"] = "HOLD" if decision == "Reject" else selected["bill_treatment"]
    new_log = list(log)
    new_log.append({
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "exception_id": exception_id,
        "ai_recommended_action_id": recommended["id"],
        "human_decision": decision,
        "chosen_action_id": final_action_id,
        "note": str(note or "").strip(),
        "actor": str(actor).strip(),
    })
    return updated, new_log


def mark_reread_done(exceptions_df, exception_id):
    """Prevent legacy one-click approval that lacks field evidence and a reason."""
    raise ValueError("Record and approve field evidence with a reason instead.")


def supervisor_decision(exceptions_df, exception_id, treatment=None, note=None):
    """Resolve an escalation; explicit decisions require evidence and valid treatment."""
    index = _find_exception(exceptions_df, exception_id)
    if exceptions_df.loc[index, "status"] != "Escalated":
        raise ValueError("Only escalated exceptions can be resolved by a supervisor.")
    if treatment not in ("RELEASE", "ESTIMATE", "HOLD"):
        raise ValueError("Select a valid billing treatment.")
    if not str(note or "").strip():
        raise ValueError("Record the evidence and reason for the supervisor decision.")
    row = exceptions_df.loc[index]
    value = row["units_consumed"] if treatment == "RELEASE" else row["avg_units"]
    if treatment != "HOLD" and (pd.isna(value) or not math.isfinite(float(value)) or float(value) < 0):
        raise ValueError("The chosen treatment has no valid non-negative usage value.")
    updated = exceptions_df.copy(deep=True)
    updated.loc[index, "status"] = "Held" if treatment == "HOLD" else "Resolved"
    if treatment is not None:
        updated.loc[index, "bill_treatment"] = treatment
    return updated


def record_field_reread(exceptions_df, exception_id, reading, note):
    """Record field evidence without approving it or changing the source reading."""
    index = _find_exception(exceptions_df, exception_id)
    row = exceptions_df.loc[index]
    if row["status"] != "Held":
        raise ValueError("Only held exceptions can receive a field result.")
    if row.get("work_order_status") != "Dispatched":
        raise ValueError("Dispatch a field work order before recording its result.")
    if not str(note or "").strip():
        raise ValueError("Record the field evidence or observation.")
    previous = row["previous_reading"]
    if pd.isna(previous) or pd.isna(reading) or not math.isfinite(float(reading)) or float(reading) < float(previous):
        raise ValueError("A re-read must be a valid register value at least as high as the previous reading; escalate possible rollover or replacement separately.")
    updated = exceptions_df.copy(deep=True)
    updated.loc[index, "field_reading"] = float(reading)
    updated.loc[index, "field_note"] = str(note).strip()
    updated.loc[index, "reread_recorded"] = True
    updated.loc[index, "work_order_status"] = "Returned"
    return updated


def approve_field_reread(exceptions_df, readings, exception_id, note):
    """Approve field evidence and return copies with the verified value applied."""
    index = _find_exception(exceptions_df, exception_id)
    row = exceptions_df.loc[index]
    if (row["status"] != "Held" or row.get("work_order_status") != "Returned"
            or row.get("reread_recorded") != True or pd.isna(row.get("field_reading"))):
        raise ValueError("A held case needs a recorded field result before approval.")
    if not str(note or "").strip():
        raise ValueError("Explain why the field result is approved.")
    matches = readings.index[(readings["meter_id"] == row["meter_id"]) & (readings["billing_period"] == row["billing_period"])]
    if len(matches) != 1:
        raise ValueError("The source reading could not be uniquely identified.")
    current = float(row["field_reading"])
    units = current - float(row["previous_reading"])
    updated = exceptions_df.copy(deep=True)
    updated.loc[index, "original_current_reading"] = row["current_reading"]
    updated.loc[index, "original_units_consumed"] = row["units_consumed"]
    if "reading_source" in readings.columns:
        updated.loc[index, "original_reading_source"] = readings.loc[matches[0], "reading_source"]
    if "reading_status" in readings.columns:
        updated.loc[index, "original_reading_status"] = readings.loc[matches[0], "reading_status"]
    updated.loc[index, "current_reading"] = current
    updated.loc[index, "units_consumed"] = units
    updated.loc[index, "status"] = "Resolved"
    updated.loc[index, "bill_treatment"] = "RELEASE"
    updated.loc[index, "work_order_status"] = "Completed"
    updated_readings = readings.copy(deep=True)
    if "reading_source" in updated_readings.columns:
        updated.loc[index, "original_reading_source"] = updated_readings.loc[matches[0], "reading_source"]
        updated_readings.loc[matches[0], "reading_source"] = "Field re-read"
    if "reading_status" in updated_readings.columns:
        updated.loc[index, "original_reading_status"] = updated_readings.loc[matches[0], "reading_status"]
        updated_readings.loc[matches[0], "reading_status"] = "Verified"
    updated_readings.loc[matches[0], "current_reading"] = current
    updated_readings.loc[matches[0], "units_consumed"] = units
    if "reading_source" in updated_readings.columns:
        updated_readings.loc[matches[0], "reading_source"] = "Field re-read"
    if "reading_status" in updated_readings.columns:
        updated_readings.loc[matches[0], "reading_status"] = "Human approved"
    return updated, updated_readings


def create_field_order(exceptions_df, exception_id, note):
    """Request field verification, without assuming every held case needs a visit."""
    index = _find_exception(exceptions_df, exception_id)
    row = exceptions_df.loc[index]
    if row["status"] != "Held":
        raise ValueError("Only held cases can have a field request.")
    if not str(note or "").strip():
        raise ValueError("Explain why a field check is needed.")
    current = row.get("work_order_status")
    if pd.notna(current) and current in ("Requested", "Dispatched", "Returned"):
        raise ValueError("This case already has an active field request.")
    updated = exceptions_df.copy(deep=True)
    updated.loc[index, "work_order_id"] = f"WO-{exception_id}"
    updated.loc[index, "work_order_status"] = "Requested"
    updated.loc[index, "work_order_reason"] = str(note).strip()
    return updated


def dispatch_field_order(exceptions_df, exception_id, technician):
    """Assign a simulated technician to a requested work order."""
    index = _find_exception(exceptions_df, exception_id)
    if exceptions_df.loc[index].get("work_order_status") != "Requested":
        raise ValueError("Only a requested field order can be dispatched.")
    if not str(technician or "").strip():
        raise ValueError("Choose a technician before dispatch.")
    updated = exceptions_df.copy(deep=True)
    updated.loc[index, "work_order_status"] = "Dispatched"
    updated.loc[index, "field_technician"] = str(technician).strip()
    return updated


def reject_field_reread(exceptions_df, exception_id, note):
    """Reject a returned result and re-open the order for another field check."""
    index = _find_exception(exceptions_df, exception_id)
    row = exceptions_df.loc[index]
    if row["status"] != "Held" or row.get("work_order_status") != "Returned":
        raise ValueError("A returned field result is required before it can be rejected.")
    if not str(note or "").strip():
        raise ValueError("Explain why the field result was rejected.")
    updated = exceptions_df.copy(deep=True)
    updated.loc[index, "rejected_field_reading"] = row["field_reading"]
    updated.loc[index, "rejected_field_note"] = row["field_note"]
    updated.loc[index, "work_order_status"] = "Requested"
    updated.loc[index, "work_order_reason"] = str(note).strip()
    updated.loc[index, "reread_recorded"] = False
    updated.loc[index, "field_reading"] = float("nan")
    updated.loc[index, "field_note"] = ""
    return updated


def log_event(log, exception_id, decision, action, note, actor):
    """Record an auditable simulated human handoff with its reason and actor."""
    if not str(note or "").strip() or not str(actor or "").strip():
        raise ValueError("An actor and reason are required.")
    return [*log, {"timestamp": datetime.now(timezone.utc).isoformat(),
        "exception_id": exception_id, "ai_recommended_action_id": None,
        "human_decision": decision, "chosen_action_id": action,
        "note": str(note).strip(), "actor": str(actor).strip()}]
