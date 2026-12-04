"""Template-based explanations grounded in Utilix decision knowledge."""

import re
from collections import Counter

import pandas as pd


def _value(row, key, fallback=None):
    """Return a row value while replacing nulls with a safe fallback."""
    value = row.get(key, fallback)
    return fallback if value is None or pd.isna(value) else value


def _formatted(value, decimals=0):
    """Format a nullable numeric value with grouped digits."""
    if value is None or pd.isna(value):
        return "not available"
    return f"{float(value):,.{decimals}f}"


def _subtype_for(row):
    """Resolve the implicit consecutive-missing subtype for its template."""
    subtype = _value(row, "subtype", None)
    if subtype:
        return subtype
    if row["exception_type"] == "MISSING_READING" and int(_value(row, "consecutive_missing", 1)) >= 2:
        return "CONSECUTIVE_MISSING"
    return None


def _block(exception, subtype):
    """Choose a subtype-specific block or the exception's default block."""
    return exception.get("subtypes", {}).get(subtype, exception.get("default"))


def explain(exception_row, readings, knowledge):
    """Fill the matching decision template and return causes and actions."""
    row = exception_row.to_dict() if hasattr(exception_row, "to_dict") else dict(exception_row)
    exception = knowledge["decision"]["exception_types"][row["exception_type"]]
    subtype = _subtype_for(row)
    block = _block(exception, subtype)
    rules = knowledge["technical"]["rules"]
    meter_history = readings[readings["meter_id"] == row["meter_id"]]
    last_year_period = f"{int(str(row['billing_period'])[:4]) - 1:04d}-{str(row['billing_period'])[5:]}"
    matching = meter_history.loc[
        meter_history["billing_period"] == last_year_period, "units_consumed"
    ]
    units_last_year = matching.iloc[0] if not matching.empty else None
    install = str(row["billing_period"])
    if "install_date" in row:
        install = str(row["install_date"])
    else:
        meter_reading = meter_history.iloc[-1] if not meter_history.empty else None
        if meter_reading is not None and "install_date" in meter_reading:
            install = str(meter_reading["install_date"])
    if "meters" in knowledge:
        found = knowledge["meters"].loc[knowledge["meters"]["meter_id"] == row["meter_id"], "install_date"]
        if not found.empty:
            install = str(found.iloc[0])

    values = {
        "meter_id": str(row["meter_id"]),
        "billing_period": str(row["billing_period"]),
        "consecutive_text": "It was also missing last cycle." if int(_value(row, "consecutive_missing", 1)) >= 2 else "",
        "previous_reading": _formatted(_value(row, "previous_reading")),
        "current_reading": _formatted(_value(row, "current_reading")),
        "register_max": _formatted(rules["register_max"]),
        "corrected_units": _formatted(_value(row, "corrected_units")),
        "avg_units": _formatted(_value(row, "avg_units")),
        "units_consumed": _formatted(_value(row, "units_consumed")),
        "ratio": _formatted(_value(row, "ratio"), 1),
        "units_last_year": _formatted(units_last_year),
        "install_date": install,
        "impact_inr": _formatted(_value(row, "estimated_impact_inr")),
    }

    def fill(template):
        """Fill one local decision template using formatted exception facts."""
        return template.format_map(values).strip()

    causes = []
    matching_cause = {
        "POSSIBLE_ROLLOVER": "ROLLOVER",
        "POSSIBLE_METER_REPLACEMENT": "REPLACED",
        "READING_ERROR": "ENTRY_ERROR",
        "SEASONAL_PATTERN_MATCH": "SEASONAL",
        "CONSECUTIVE_MISSING": "COMMS",
    }.get(subtype)
    for cause in exception["causes"]:
        causes.append({
            **cause,
            "likelihood": "Most likely" if cause["id"] == matching_cause else "Possible",
        })
    actions = [dict(action) for action in block["actions"]]
    recommended = next((action for action in actions if action.get("recommended")), None)
    confidence = (
        "High"
        if subtype in ("POSSIBLE_ROLLOVER", "SEASONAL_PATTERN_MATCH", "READING_ERROR")
        else "Medium"
    )
    return {
        "why": fill(block["why"]),
        "impact": fill(block["impact"]),
        "next": fill(block["next"]),
        "causes": causes,
        "actions": actions,
        "recommended_action_id": recommended["id"] if recommended else None,
        "confidence": confidence,
    }


def rewrite_with_llm(text):
    """Rewrite text only with a configured provider and preserve its numbers."""
    from engine.llm import generate

    try:
        rewritten = generate(
            "Rewrite for clarity. Keep the same number and order of lines, with at most 3 sentences total. Do not change any number, ID or unit. Do not add facts.",
            text,
        )
    except Exception:
        return text
    if not rewritten:
        return text
    number_pattern = re.compile(r"\d[\d,]*(?:\.\d+)?")
    if Counter(number_pattern.findall(rewritten)) != Counter(number_pattern.findall(text)):
        return text
    return rewritten


def rewrite_fields(fields):
    """Rewrite the explanation together while preserving numeric facts in each field."""
    original = list(fields.values())
    rewritten = rewrite_with_llm("\n".join(original)).splitlines()
    if len(rewritten) != len(original) or any(not line.strip() for line in rewritten):
        return fields
    numbers = re.compile(r"\d[\d,]*(?:\.\d+)?")
    if any(Counter(numbers.findall(before)) != Counter(numbers.findall(after))
           for before, after in zip(original, rewritten)):
        return fields
    return dict(zip(fields, rewritten))
