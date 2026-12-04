"""Tariff and billing-run contracts for Utilix."""


def tariff_bill(units, customer_type):
    """Calculate a simulated bill for the supplied usage and customer type.

    Args:
        units: Units consumed for the billing period.
        customer_type: Customer category, such as Residential or Commercial.

    Returns:
        The simulated bill amount as a float.
    """
    raise NotImplementedError("Tariff calculation is not implemented yet.")


def build_billing_run(readings, exceptions_df, customers, current_period):
    """Separate billable accounts from excluded accounts for a billing period.

    Args:
        readings: Meter readings for the billing period.
        exceptions_df: Detected exceptions and their current statuses.
        customers: Customer records keyed by account.
        current_period: Billing period to prepare in YYYY-MM format.

    Returns:
        A tuple of billable and excluded DataFrames.
    """
    raise NotImplementedError("Billing-run construction is not implemented yet.")


def can_release(exceptions_df):
    """Check whether any pending exception blocks release to billing.

    Args:
        exceptions_df: Detected exceptions and their current statuses.

    Returns:
        A tuple containing the release decision and a reason string.
    """
    raise NotImplementedError("Billing release checks are not implemented yet.")
