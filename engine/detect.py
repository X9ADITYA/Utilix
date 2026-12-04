"""Rule-based exception detection contract for Utilix."""


def detect_exceptions(readings, customers, meters, knowledge, current_period):
    """Detect current-cycle exceptions using readings, reference data, and rules.

    Args:
        readings: Historical and current meter reading records.
        customers: Customer records keyed by account.
        meters: Meter metadata keyed by meter.
        knowledge: Loaded technical and decision knowledge.
        current_period: Billing period to evaluate in YYYY-MM format.

    Returns:
        A DataFrame with one row per detected exception.
    """
    raise NotImplementedError("Exception detection is not implemented yet.")
