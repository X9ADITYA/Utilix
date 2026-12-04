"""Human decision application contract for Utilix."""


def apply_decision(
    exceptions_df, log, exception_id, decision, chosen_action_id, note, knowledge
):
    """Apply a human decision and append it to the decision log.

    Args:
        exceptions_df: Current exception records and statuses.
        log: Existing list of decision-log records.
        exception_id: Identifier of the exception being reviewed.
        decision: Human response, such as Accept, Edit, or Reject.
        chosen_action_id: Action selected from the exception's action list.
        note: Optional note, or the required reason when rejecting.
        knowledge: Loaded decision knowledge.

    Returns:
        A tuple containing updated exception records and the updated log.
    """
    raise NotImplementedError("Decision handling is not implemented yet.")
