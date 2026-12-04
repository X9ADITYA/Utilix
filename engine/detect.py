"""Rule-based detection for missing, negative, and unusually high readings."""

import numpy as np
import pandas as pd

from engine.billing import tariff_bill


OUTPUT_COLUMNS = [
    "exception_id",
    "meter_id",
    "account_id",
    "customer_type",
    "zone",
    "billing_period",
    "exception_type",
    "subtype",
    "severity",
    "previous_reading",
    "current_reading",
    "units_consumed",
    "avg_units",
    "ratio",
    "corrected_units",
    "consecutive_missing",
    "estimated_impact_inr",
    "anomaly_score",
    "status",
]


def _number(value):
    """Return a finite float or None for nullable reading values."""
    if pd.isna(value):
        return None
    result = float(value)
    return result if np.isfinite(result) else None


def detect_exceptions(readings, customers, meters, knowledge, current_period):
    """Detect current-cycle exceptions using prior readings and local rules."""
    rules = knowledge["technical"]["rules"]
    current = readings[readings["billing_period"] == current_period].copy()
    customer_by_account = customers.set_index("account_id")
    meter_by_id = meters.set_index("meter_id")
    records = []
    anomaly_features = {}
    for row in current.itertuples(index=False):
        meter_id = row.meter_id
        meter = meter_by_id.loc[meter_id]
        account_id = meter["account_id"]
        customer = customer_by_account.loc[account_id]
        history = readings[
            (readings["meter_id"] == meter_id)
            & (readings["billing_period"] < current_period)
        ].sort_values("billing_period")
        history_units = pd.to_numeric(history["units_consumed"], errors="coerce").dropna()
        if history_units.empty:
            average = 0.0
            standard_deviation = 0.0
        else:
            average = float(history_units.mean())
            standard_deviation = float(history_units.std(ddof=1) or 0.0)
            if not np.isfinite(standard_deviation):
                standard_deviation = 0.0

        previous = _number(row.previous_reading)
        current_reading = _number(row.current_reading)
        units = _number(row.units_consumed)
        anomaly_features[meter_id] = (
            units,
            units / average if units is not None and average > 0 else None,
        )
        exception_type = None
        subtype = None
        severity = None
        corrected = None
        consecutive_missing = 0

        if current_reading is None:
            exception_type = "MISSING_READING"
            previous_period = history.tail(1)
            consecutive_missing = 2 if (
                not previous_period.empty
                and pd.isna(previous_period.iloc[0]["current_reading"])
            ) else 1
            severity = (
                "High"
                if consecutive_missing >= rules["consecutive_missing_high"]
                else "Medium"
            )
            impact = tariff_bill(average, customer["customer_type"])
        elif previous is not None and current_reading < previous:
            exception_type = "NEGATIVE_CONSUMPTION"
            register_max = float(meter["register_max"])
            if (
                previous >= rules["rollover_prev_fraction"] * register_max
                and current_reading < rules["rollover_curr_fraction"] * register_max
            ):
                subtype = "POSSIBLE_ROLLOVER"
                corrected = (register_max + 1 - previous) + current_reading
                severity = "Low"
            elif str(meter["install_date"])[:7] == current_period:
                subtype = "POSSIBLE_METER_REPLACEMENT"
                severity = "Medium"
            else:
                subtype = "READING_ERROR"
                severity = "High"
            impact = tariff_bill(average, customer["customer_type"])
        elif units is not None and units >= rules["spike_floor_units"] and average > 0:
            threshold = max(
                rules["spike_multiplier"] * average,
                average + rules["spike_std_multiplier"] * standard_deviation,
            )
            if units > threshold:
                ratio = units / average
                last_year_period = f"{int(current_period[:4]) - 1:04d}-{current_period[5:]}"
                last_year = history.loc[
                    history["billing_period"] == last_year_period, "units_consumed"
                ]
                same_month_units = _number(last_year.iloc[0]) if not last_year.empty else None
                impact = max(
                    0.0,
                    tariff_bill(units, customer["customer_type"])
                    - tariff_bill(average, customer["customer_type"]),
                )
                if (
                    same_month_units is not None
                    and units <= rules["seasonal_tolerance"] * same_month_units
                ):
                    exception_type = "ABNORMAL_SPIKE"
                    subtype = "SEASONAL_PATTERN_MATCH"
                    severity = "Low"
                else:
                    exception_type = "ABNORMAL_SPIKE"
                    severity = (
                        "High"
                        if ratio >= rules["high_ratio"]
                        or impact >= rules["high_impact_inr"]
                        else "Medium"
                    )

        if exception_type is None:
            continue
        records.append({
            "meter_id": meter_id,
            "account_id": account_id,
            "customer_type": customer["customer_type"],
            "zone": customer["zone"],
            "billing_period": current_period,
            "exception_type": exception_type,
            "subtype": subtype,
            "severity": severity,
            "previous_reading": previous,
            "current_reading": current_reading,
            "units_consumed": units,
            "avg_units": average,
            "ratio": units / average if units is not None and average > 0 else None,
            "corrected_units": corrected,
            "consecutive_missing": consecutive_missing,
            "estimated_impact_inr": float(impact),
        })

    severity_order = {"High": 0, "Medium": 1, "Low": 2}
    records.sort(
        key=lambda item: (
            severity_order[item["severity"]],
            -item["estimated_impact_inr"],
            item["meter_id"],
        )
    )
    for index, record in enumerate(records, start=1):
        record["exception_id"] = f"EX-{index:04d}"
        record["anomaly_score"] = None
        record["status"] = "Pending"

    if records:
        try:
            from sklearn.ensemble import IsolationForest

            frame = pd.DataFrame.from_dict(
                anomaly_features,
                orient="index",
                columns=["units_consumed", "ratio"],
            )
            values = frame.replace(
                [np.inf, -np.inf], np.nan
            ).fillna(0.0)
            model = IsolationForest(random_state=42, contamination="auto")
            model.fit(values)
            raw = -model.score_samples(values)
            low, high = float(raw.min()), float(raw.max())
            scores = np.zeros(len(raw)) if high == low else (raw - low) / (high - low)
            score_by_meter = dict(zip(frame.index, scores))
            for record in records:
                record["anomaly_score"] = float(score_by_meter[record["meter_id"]])
        except ImportError:
            pass

    return pd.DataFrame(records, columns=OUTPUT_COLUMNS)
