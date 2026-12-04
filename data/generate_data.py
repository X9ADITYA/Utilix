"""Synthetic data generator contract for Utilix."""


def generate(seed=42, n_accounts=500, current_period="2026-11", rates=None):
    """Generate customer, meter, reading, and truth data for one billing cycle.

    Args:
        seed: Random seed for reproducible synthetic data.
        n_accounts: Number of synthetic customer accounts to generate.
        current_period: Current billing period in YYYY-MM format.
        rates: Optional exception-rate mapping.

    Returns:
        A dictionary containing customers, meters, readings, and truth data.
    """
    raise NotImplementedError("Synthetic data generation is not implemented yet.")
