"""Generate deterministic synthetic accounts, service points, meters and readings."""

import calendar
import math
import warnings
from collections.abc import Mapping
from datetime import date, datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd


DATA_DIR = Path(__file__).resolve().parent
REGISTER_MAX = 99999
REGISTER_MODULUS = REGISTER_MAX + 1
ZONES = (
    "Amethyst Nagar",
    "Violet Park",
    "Indigo Heights",
    "Lavender Cross",
    "Orchid Enclave",
    "Iris Gardens",
    "Periwinkle Colony",
    "Lilac Township",
)
DEFAULT_RATES = {"missing": 0.03, "negative": 0.01, "spike": 0.02}


def _periods(current_period):
    if not isinstance(current_period, str):
        raise ValueError("current_period must be a YYYY-MM string.")
    try:
        current = datetime.strptime(current_period, "%Y-%m")
    except ValueError as exc:
        raise ValueError("current_period must be a valid YYYY-MM string.") from exc
    if current.strftime("%Y-%m") != current_period:
        raise ValueError("current_period must be a valid YYYY-MM string.")

    month_index = current.year * 12 + current.month - 1
    result = []
    for offset in range(12, -1, -1):
        year, month_zero_based = divmod(month_index - offset, 12)
        month = month_zero_based + 1
        result.append((f"{year:04d}-{month:02d}", year, month))
    return result


def _largest_remainder(total, fractions):
    names = list(fractions)
    exact = [total * fractions[name] for name in names]
    allocated = [math.floor(value) for value in exact]
    remaining = total - sum(allocated)
    order = sorted(
        range(len(names)),
        key=lambda index: (-(exact[index] - allocated[index]), index),
    )
    for index in order[:remaining]:
        allocated[index] += 1
    return dict(zip(names, allocated))


def _exception_counts(n_accounts, rates):
    configured = DEFAULT_RATES.copy()
    if rates is not None:
        if not isinstance(rates, Mapping):
            raise ValueError("rates must be a mapping of exception names to fractions.")
        unknown = set(rates) - set(DEFAULT_RATES)
        if unknown:
            raise ValueError(f"Unknown exception rate(s): {', '.join(sorted(unknown))}.")
        for name, value in rates.items():
            if isinstance(value, bool):
                raise ValueError(f"The {name} rate must be a fraction from 0 to 1.")
            try:
                configured[name] = float(value)
            except (TypeError, ValueError) as exc:
                raise ValueError(
                    f"The {name} rate must be a fraction from 0 to 1."
                ) from exc
            if not math.isfinite(configured[name]) or not 0 <= configured[name] <= 1:
                raise ValueError(f"The {name} rate must be a fraction from 0 to 1.")

    counts = {
        name: max(1, round(configured[name] * n_accounts))
        for name in ("missing", "negative", "spike")
    }
    if sum(counts.values()) > n_accounts:
        raise ValueError("Exception rates request more unique exceptions than accounts.")
    if sum(counts.values()) > n_accounts * 0.2:
        warnings.warn(
            "The requested exception total exceeds 20% of accounts.",
            UserWarning,
            stacklevel=2,
        )
    return counts


def _monthly_factor(month):
    if month in (4, 5, 6):
        return 1.35
    if month in (12, 1, 2):
        return 0.85
    return 1.0


def _install_date(rng, current_period):
    current_year, current_month = map(int, current_period.split("-"))
    start = date(2018, 1, 1)
    end = date(2024, 12, 31)
    span = (end - start).days + 1
    while True:
        candidate = start + timedelta(days=int(rng.integers(span)))
        if (candidate.year, candidate.month) != (current_year, current_month):
            return candidate.isoformat()


def _current_cycle_install_date(current_period):
    year, month = map(int, current_period.split("-"))
    day = min(15, calendar.monthrange(year, month)[1])
    return date(year, month, day).isoformat()


def _sample_accounts(rng, candidates, count, unavailable):
    eligible = [account_id for account_id in candidates if account_id not in unavailable]
    if count > len(eligible):
        raise ValueError("Requested exceptions cannot be assigned to unique accounts.")
    if not count:
        return []
    indices = rng.choice(len(eligible), size=count, replace=False)
    return [eligible[int(index)] for index in indices]


def generate(seed=42, n_accounts=500, current_period="2026-11", rates=None, *, write_csv=True):
    """Generate synthetic customer, meter, reading, and truth data.

    Args:
        seed: Random seed for reproducible data.
        n_accounts: Account count from 100 through 1,000, in an 80/20
            Residential/Commercial split.
        current_period: Current billing month in YYYY-MM format.
        rates: Optional fractions for missing, negative, and spike exceptions.
        write_csv: Save the generated tables as CSV files when requested.

    Returns:
        A dictionary of DataFrames keyed by customers, service_points, meters,
        readings, and truth. The prototype uses one service point and meter per
        account. Truth contains one label per account for the current period.
    """
    if isinstance(n_accounts, bool) or not isinstance(n_accounts, (int, np.integer)):
        raise ValueError("n_accounts must be an integer from 100 through 1000.")
    if not 100 <= n_accounts <= 1000:
        raise ValueError("n_accounts must be an integer from 100 through 1000.")

    periods = _periods(current_period)
    rng = np.random.default_rng(seed)
    exception_counts = _exception_counts(n_accounts, rates)
    missing_subtypes = _largest_remainder(
        exception_counts["missing"],
        {"SINGLE_MISSING": 0.8, "CONSECUTIVE_MISSING": 0.2},
    )
    negative_subtypes = _largest_remainder(
        exception_counts["negative"],
        {
            "POSSIBLE_ROLLOVER": 0.4,
            "POSSIBLE_METER_REPLACEMENT": 0.2,
            "READING_ERROR": 0.4,
        },
    )
    spike_subtypes = _largest_remainder(
        exception_counts["spike"],
        {"HIGH": 0.6, "MEDIUM": 0.2, "SEASONAL_PATTERN_MATCH": 0.2},
    )
    if periods[-1][2] != 11 and spike_subtypes["SEASONAL_PATTERN_MATCH"]:
        redistributed = _largest_remainder(
            spike_subtypes["SEASONAL_PATTERN_MATCH"],
            {"HIGH": 0.75, "MEDIUM": 0.25},
        )
        spike_subtypes["HIGH"] += redistributed["HIGH"]
        spike_subtypes["MEDIUM"] += redistributed["MEDIUM"]
        spike_subtypes["SEASONAL_PATTERN_MATCH"] = 0

    customer_type_counts = _largest_remainder(
        n_accounts, {"Residential": 0.8, "Commercial": 0.2}
    )
    customer_types = (
        ["Residential"] * customer_type_counts["Residential"]
        + ["Commercial"] * customer_type_counts["Commercial"]
    )
    rng.shuffle(customer_types)
    account_ids = [f"ACC-{index:04d}" for index in range(1, n_accounts + 1)]
    customer_type_by_account = dict(zip(account_ids, customer_types))
    base_units_by_account = {}
    for account_id in account_ids:
        mean, spread = (
            (180.0, 60.0)
            if customer_type_by_account[account_id] == "Residential"
            else (900.0, 250.0)
        )
        base_units_by_account[account_id] = float(
            np.clip(rng.normal(mean, spread), mean * 0.45, mean * 1.65)
        )
    residential_accounts = [
        account_id
        for account_id in account_ids
        if customer_type_by_account[account_id] == "Residential"
    ]
    commercial_accounts = [
        account_id
        for account_id in account_ids
        if customer_type_by_account[account_id] == "Commercial"
    ]

    meter_ids = {account_id: f"MTR-{index:04d}" for index, account_id in enumerate(account_ids, 1)}
    rollover_account_count = negative_subtypes["POSSIBLE_ROLLOVER"]
    potential_rollover_accounts = _sample_accounts(
        rng,
        residential_accounts,
        max(3, rollover_account_count),
        set(),
    )
    festival_count = spike_subtypes["SEASONAL_PATTERN_MATCH"]
    festival_accounts = _sample_accounts(
        rng, commercial_accounts, festival_count, set()
    )

    assigned = set(potential_rollover_accounts[rollover_account_count:])
    assigned.update(festival_accounts)
    exception_by_account = {}

    def assign(accounts, exception, subtype):
        for account_id in accounts:
            exception_by_account[account_id] = (exception, subtype)
            assigned.add(account_id)

    rollover_accounts = potential_rollover_accounts[:rollover_account_count]
    assign(rollover_accounts, "NEGATIVE_CONSUMPTION", "POSSIBLE_ROLLOVER")

    medium_candidates = [
        account_id
        for account_id in residential_accounts
        if base_units_by_account[account_id] <= 150
    ]
    medium_accounts = _sample_accounts(
        rng,
        medium_candidates,
        spike_subtypes["MEDIUM"],
        assigned,
    )
    assign(medium_accounts, "ABNORMAL_SPIKE", "MEDIUM")

    replacement_accounts = _sample_accounts(
        rng, account_ids, negative_subtypes["POSSIBLE_METER_REPLACEMENT"], assigned
    )
    assign(
        replacement_accounts,
        "NEGATIVE_CONSUMPTION",
        "POSSIBLE_METER_REPLACEMENT",
    )
    error_accounts = _sample_accounts(
        rng, account_ids, negative_subtypes["READING_ERROR"], assigned
    )
    assign(error_accounts, "NEGATIVE_CONSUMPTION", "READING_ERROR")

    consecutive_accounts = _sample_accounts(
        rng, account_ids, missing_subtypes["CONSECUTIVE_MISSING"], assigned
    )
    assign(consecutive_accounts, "MISSING_READING", "CONSECUTIVE_MISSING")
    single_missing_accounts = _sample_accounts(
        rng, account_ids, missing_subtypes["SINGLE_MISSING"], assigned
    )
    assign(single_missing_accounts, "MISSING_READING", "SINGLE_MISSING")

    seasonal_accounts = festival_accounts
    assign(seasonal_accounts, "ABNORMAL_SPIKE", "SEASONAL_PATTERN_MATCH")
    high_accounts = _sample_accounts(
        rng, account_ids, spike_subtypes["HIGH"], assigned
    )
    assign(high_accounts, "ABNORMAL_SPIKE", "HIGH")
    current_install_accounts = list(replacement_accounts)
    if not current_install_accounts:
        eligible_accounts = [
            account_id for account_id in account_ids
            if exception_by_account.get(account_id, (None, None))[0]
            != "NEGATIVE_CONSUMPTION"
        ]
        if not eligible_accounts:
            raise ValueError("Unable to select a meter for the cycle installation.")
        current_install_accounts = [eligible_accounts[0]]

    customers_rows = []
    service_points_rows = []
    meters_rows = []
    for index, account_id in enumerate(account_ids, 1):
        customer_type = customer_type_by_account[account_id]
        service_point_id = f"SP-{index:04d}"
        zone = ZONES[int(rng.integers(len(ZONES)))]
        customers_rows.append(
            {
                "customer_id": f"CUS-{index:04d}",
                "account_id": account_id,
                "service_point_id": service_point_id,
                "customer_type": customer_type,
                "zone": zone,
                "tariff_category": f"{customer_type} Standard",
            }
        )
        service_points_rows.append({
            "service_point_id": service_point_id,
            "account_id": account_id,
            "zone": zone,
            "service_type": "Electricity",
        })
        is_replacement = account_id in current_install_accounts
        install_date = (
            _current_cycle_install_date(current_period)
            if is_replacement
            else _install_date(rng, current_period)
        )
        meters_rows.append(
            {
                "meter_id": meter_ids[account_id],
                "account_id": account_id,
                "service_point_id": service_point_id,
                "meter_type": (
                    "Smart single-phase"
                    if customer_type == "Residential"
                    else "Smart three-phase"
                ),
                "install_date": install_date,
                "register_max": REGISTER_MAX,
            }
        )

    readings_rows = []
    truth_rows = []
    current_period_index = len(periods) - 1
    replacement_account_set = set(replacement_accounts)
    for account_id in account_ids:
        customer_type = customer_type_by_account[account_id]
        service_point_id = f"SP-{account_id.rsplit('-', 1)[-1]}"
        base_units = base_units_by_account[account_id]
        monthly_units = []
        festival_noise = float(rng.uniform(0.92, 1.08))

        for period_index, (_, _, month) in enumerate(periods):
            noise = float(rng.uniform(0.92, 1.08))
            if account_id in festival_accounts and month == 11:
                noise = festival_noise
                seasonal_multiplier = 24.0
            else:
                seasonal_multiplier = _monthly_factor(month)
            units = max(
                21,
                int(round(base_units * seasonal_multiplier * noise)),
            )
            monthly_units.append(units)

        history_units = monthly_units[:current_period_index]
        current_exception = exception_by_account.get(account_id)
        if current_exception == ("ABNORMAL_SPIKE", "HIGH"):
            average = float(np.mean(history_units))
            monthly_units[-1] = int(round(average * float(rng.uniform(4.5, 7.5))))
        elif current_exception == ("ABNORMAL_SPIKE", "MEDIUM"):
            average = float(np.mean(history_units))
            monthly_units[-1] = int(math.ceil(average * 3.2))
        if account_id in rollover_accounts:
            monthly_units[-1] = max(125, monthly_units[-1])

        opening_reading = None
        if account_id in potential_rollover_accounts:
            target_previous = 99900 if account_id in rollover_accounts else 99000
            opening_reading = target_previous - sum(history_units)
        else:
            projected_total = sum(monthly_units)
            max_opening = min(
                60000,
                REGISTER_MAX - projected_total,
            )
            if max_opening < 1000:
                raise ValueError(
                    "Generated monthly consumption exceeds the meter register capacity."
                )
            opening_reading = int(rng.integers(1000, max_opening + 1))

        if opening_reading < 1000 or opening_reading > REGISTER_MAX:
            raise ValueError("Unable to create a valid opening meter reading.")

        previous_reading = opening_reading
        last_actual_reading = opening_reading
        account_rows = []
        for period_index, (period, year, month) in enumerate(periods):
            reading_date = date(
                year, month, calendar.monthrange(year, month)[1]
            ).isoformat()
            previous_for_row = previous_reading
            current_reading = (
                None
                if previous_for_row is None
                else previous_for_row + monthly_units[period_index]
            )

            if period_index == current_period_index:
                if account_id in consecutive_accounts:
                    previous_for_row = last_actual_reading
                    current_reading = None
                elif account_id in single_missing_accounts:
                    current_reading = None
                elif current_exception == (
                    "NEGATIVE_CONSUMPTION",
                    "POSSIBLE_ROLLOVER",
                ):
                    current_reading = (
                        previous_for_row
                        + monthly_units[period_index]
                        - REGISTER_MODULUS
                    )
                elif account_id in replacement_account_set:
                    current_reading = 500
                elif current_exception == (
                    "NEGATIVE_CONSUMPTION",
                    "READING_ERROR",
                ):
                    current_reading = previous_for_row - 30

            if period_index == current_period_index - 1 and account_id in consecutive_accounts:
                current_reading = None

            if current_reading is None or previous_for_row is None:
                units_consumed = None
            else:
                units_consumed = current_reading - previous_for_row

            account_rows.append(
                {
                    "meter_id": meter_ids[account_id],
                    "service_point_id": service_point_id,
                    "billing_period": period,
                    "reading_date": reading_date,
                    "reading_source": "Not received" if current_reading is None else "Smart meter",
                    "reading_status": "Missing" if current_reading is None else "Received",
                    "previous_reading": previous_for_row,
                    "current_reading": current_reading,
                    "units_consumed": units_consumed,
                }
            )
            previous_reading = current_reading
            if current_reading is not None:
                last_actual_reading = current_reading

        readings_rows.extend(account_rows)
        true_exception, true_subtype = exception_by_account.get(
            account_id, ("NONE", None)
        )
        truth_rows.append(
            {
                "meter_id": meter_ids[account_id],
                "billing_period": current_period,
                "true_exception": true_exception,
                "true_subtype": true_subtype,
            }
        )

    customers = pd.DataFrame(
        customers_rows,
        columns=[
            "customer_id",
            "account_id",
            "service_point_id",
            "customer_type",
            "zone",
            "tariff_category",
        ],
    )
    service_points = pd.DataFrame(service_points_rows, columns=[
        "service_point_id", "account_id", "zone", "service_type",
    ])
    meters = pd.DataFrame(
        meters_rows,
        columns=[
            "meter_id",
            "account_id",
            "service_point_id",
            "meter_type",
            "install_date",
            "register_max",
        ],
    )
    readings = pd.DataFrame(
        readings_rows,
        columns=[
            "meter_id",
            "service_point_id",
            "billing_period",
            "reading_date",
            "reading_source",
            "reading_status",
            "previous_reading",
            "current_reading",
            "units_consumed",
        ],
    )
    for column in ("previous_reading", "current_reading", "units_consumed"):
        readings[column] = pd.array(readings[column], dtype="Int64")
    truth = pd.DataFrame(
        truth_rows,
        columns=[
            "meter_id",
            "billing_period",
            "true_exception",
            "true_subtype",
        ],
    )

    if write_csv:
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        for name, frame in (
            ("customers", customers),
            ("service_points", service_points),
            ("meters", meters),
            ("readings", readings),
            ("truth", truth),
        ):
            frame.to_csv(DATA_DIR / f"{name}.csv", index=False)

    return {
        "customers": customers,
        "service_points": service_points,
        "meters": meters,
        "readings": readings,
        "truth": truth,
    }
