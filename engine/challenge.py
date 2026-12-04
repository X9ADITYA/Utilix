"""Manual-versus-assisted challenge contract for Utilix."""


def build_challenge(readings, exceptions_df, customers, seed=7):
    """Build a reproducible challenge set containing readings and known faults.

    Args:
        readings: Historical and current meter readings.
        exceptions_df: Detected exceptions for the current cycle.
        customers: Customer records keyed by account.
        seed: Random seed used to choose and shuffle challenge rows.

    Returns:
        A DataFrame containing the challenge rows.
    """
    raise NotImplementedError("Challenge construction is not implemented yet.")
