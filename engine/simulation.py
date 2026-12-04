"""Live exception injection contract for Utilix."""


def inject_exception(
    readings, meters, customers, meter_id, exception_type, period, seed=1
):
    """Return readings with a simulated exception injected for one meter.

    Args:
        readings: Existing historical and current meter readings.
        meters: Meter metadata used to interpret the selected meter.
        customers: Customer records associated with the meter.
        meter_id: Identifier of the meter to modify.
        exception_type: Exception type to inject.
        period: Billing period to modify in YYYY-MM format.
        seed: Random seed for reproducible injected values.

    Returns:
        A new DataFrame containing the modified readings.
    """
    raise NotImplementedError("Exception injection is not implemented yet.")
