"""Apply auditable human decisions to exception records."""

from datetime import datetime, timezone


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
    exceptions_df, log, exception_id, decision, chosen_action_id, note, knowledge
):
    """Return copied exception and log objects with one human choice applied."""
    if decision not in ("Accept", "Edit", "Reject"):
        raise ValueError("decision must be Accept, Edit, or Reject.")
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
    new_log = list(log)
    new_log.append({
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "exception_id": exception_id,
        "ai_recommended_action_id": recommended["id"],
        "human_decision": decision,
        "chosen_action_id": final_action_id,
        "note": str(note or "").strip(),
    })
    return updated, new_log


def mark_reread_done(exceptions_df, exception_id):
    """Mark a held item resolved after a simulated confirmed re-read."""
    index = _find_exception(exceptions_df, exception_id)
    if exceptions_df.loc[index, "status"] != "Held":
        raise ValueError("Only held exceptions can be marked re-read done.")
    updated = exceptions_df.copy(deep=True)
    updated.loc[index, "status"] = "Resolved"
    return updated


def supervisor_decision(exceptions_df, exception_id):
    """Resolve an escalated item after a simulated supervisor review."""
    index = _find_exception(exceptions_df, exception_id)
    if exceptions_df.loc[index, "status"] != "Escalated":
        raise ValueError("Only escalated exceptions can be resolved by a supervisor.")
    updated = exceptions_df.copy(deep=True)
    updated.loc[index, "status"] = "Resolved"
    return updated
