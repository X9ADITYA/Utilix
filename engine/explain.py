"""Exception explanation contract for Utilix."""


def explain(exception_row, readings, knowledge):
    """Explain an exception with its impact, causes, and recommended actions.

    Args:
        exception_row: The exception record to explain.
        readings: Historical meter readings for context.
        knowledge: Loaded technical and decision knowledge.

    Returns:
        A dictionary containing explanation text, causes, actions, and confidence.
    """
    raise NotImplementedError("Exception explanations are not implemented yet.")
