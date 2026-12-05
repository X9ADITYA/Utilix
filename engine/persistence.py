"""Portable, opt-in backups for one synthetic simulator session.

Backups are JSON, not pickle: loading one never executes Python objects.  Files
are downloaded to the learner's device, not written to shared server storage.
The format intentionally excludes credentials, prompts and chat history.
"""

import json
import math
from datetime import date, datetime

import numpy as np
import pandas as pd


VERSION = 1
MAX_BACKUP_BYTES = 16 * 1024 * 1024
MAX_FRAME_ROWS = 100_000
MAX_FRAME_COLUMNS = 100
MAX_DEPTH = 24

# Deliberately avoid serialising the entire Streamlit session or environment.
BACKUP_KEYS = (
    "cycle_loaded", "readings", "customers", "meters", "service_points", "exceptions",
    "decision_log", "selected_exception_id", "challenge_cycle",
    "challenge_state", "learn_state", "learner_mode", "role_shadow",
    "sim_mission_id", "sim_mission_phase",
)
REQUIRED_FRAMES = {
    "readings": {"meter_id", "billing_period", "previous_reading", "current_reading", "units_consumed"},
    "customers": {"account_id", "customer_type"},
    "meters": {"meter_id"},
    "exceptions": {"exception_id", "meter_id", "billing_period", "status", "exception_type"},
}


def _encode(value, depth=0):
    if depth > MAX_DEPTH:
        raise ValueError("Backup has too many nested levels.")
    if isinstance(value, pd.DataFrame):
        if len(value) > MAX_FRAME_ROWS or len(value.columns) > MAX_FRAME_COLUMNS:
            raise ValueError("A table is too large for a session backup.")
        if not value.columns.is_unique or not all(isinstance(c, str) for c in value.columns):
            raise ValueError("Table columns must be unique strings.")
        return {"__kind__": "table", "columns": list(value.columns),
                "index": [_encode(v, depth + 1) for v in value.index],
                "data": [[_encode(v, depth + 1) for v in row]
                         for row in value.itertuples(index=False, name=None)]}
    if isinstance(value, np.generic):
        value = value.item()
    if value is None or value is pd.NA or value is pd.NaT:
        return None
    if isinstance(value, (datetime, date, pd.Timestamp)):
        return {"__kind__": "date", "value": value.isoformat()}
    if isinstance(value, bool) or isinstance(value, (str, int)):
        return value
    if isinstance(value, float):
        return value if math.isfinite(value) else None
    if isinstance(value, (list, tuple)):
        return [_encode(v, depth + 1) for v in value]
    if isinstance(value, dict):
        if not all(isinstance(k, str) and k != "__kind__" for k in value):
            raise ValueError("Backup dictionaries must have ordinary string keys.")
        return {k: _encode(v, depth + 1) for k, v in value.items()}
    raise ValueError(f"Unsupported value in backup: {type(value).__name__}.")


def _decode(value, depth=0):
    if depth > MAX_DEPTH:
        raise ValueError("Backup has too many nested levels.")
    if isinstance(value, list):
        return [_decode(v, depth + 1) for v in value]
    if not isinstance(value, dict):
        if isinstance(value, float) and not math.isfinite(value):
            raise ValueError("Backup contains an invalid number.")
        return value
    kind = value.get("__kind__")
    if kind == "date":
        if set(value) != {"__kind__", "value"} or not isinstance(value["value"], str):
            raise ValueError("Invalid date value.")
        try:
            return datetime.fromisoformat(value["value"])
        except ValueError as exc:
            raise ValueError("Invalid date value.") from exc
    if kind == "table":
        if set(value) != {"__kind__", "columns", "index", "data"}:
            raise ValueError("Invalid table format.")
        columns, index, rows = value["columns"], value["index"], value["data"]
        if (not isinstance(columns, list) or len(columns) > MAX_FRAME_COLUMNS
                or not all(isinstance(c, str) for c in columns)
                or len(set(columns)) != len(columns)
                or not isinstance(index, list) or not isinstance(rows, list)
                or len(rows) > MAX_FRAME_ROWS or len(rows) != len(index)):
            raise ValueError("Invalid table dimensions.")
        if not all(isinstance(row, list) and len(row) == len(columns) for row in rows):
            raise ValueError("Invalid table rows.")
        decoded_index = [_decode(v, depth + 1) for v in index]
        if not all(isinstance(v, (str, int, float)) and not isinstance(v, bool) for v in decoded_index):
            raise ValueError("Invalid table index.")
        decoded_rows = [[_decode(v, depth + 1) for v in row] for row in rows]
        if any(isinstance(cell, (dict, list, pd.DataFrame)) for row in decoded_rows for cell in row):
            raise ValueError("Table cells must be scalar values.")
        return pd.DataFrame(decoded_rows, columns=columns, index=decoded_index)
    if kind is not None:
        raise ValueError("Unsupported backup value.")
    return {k: _decode(v, depth + 1) for k, v in value.items()}


def _validate(state):
    if not isinstance(state, dict) or not set(state).issubset(BACKUP_KEYS):
        raise ValueError("Backup contains unsupported session data.")
    if not isinstance(state.get("cycle_loaded"), bool):
        raise ValueError("Backup is missing its cycle status.")
    for key in ("challenge_state", "learn_state", "role_shadow", "challenge_cycle"):
        if key in state and state[key] is not None and not isinstance(state[key], dict):
            raise ValueError(f"Invalid {key} data.")
    if "decision_log" in state and (not isinstance(state["decision_log"], list)
                                    or not all(isinstance(v, dict) for v in state["decision_log"])):
        raise ValueError("Invalid decision log.")
    if state["cycle_loaded"]:
        for key, columns in REQUIRED_FRAMES.items():
            frame = state.get(key)
            if not isinstance(frame, pd.DataFrame) or not columns.issubset(frame.columns):
                raise ValueError(f"Backup is missing required {key} data.")
        ids = state["exceptions"]["exception_id"]
        if ids.isna().any() or ids.duplicated().any():
            raise ValueError("Backup has invalid exception IDs.")
        if not set(state["exceptions"]["status"]).issubset({"Pending", "Held", "Escalated", "Resolved"}):
            raise ValueError("Backup has invalid exception statuses.")
        selected = state.get("selected_exception_id")
        if selected is not None and selected not in set(ids):
            raise ValueError("Selected case is not in the backup.")
        challenge = state.get("challenge_cycle")
        if challenge is not None:
            if not all(isinstance(challenge.get(k), pd.DataFrame) for k in ("readings", "truth", "exceptions")):
                raise ValueError("Backup has an incomplete comparison sample.")
    return state


def make_backup(session):
    """Return UTF-8 JSON bytes containing only permitted simulator data.

    Timers and billing previews are deliberately discarded; elapsed monotonic
    clock values cannot be resumed, and billing should be recalculated.
    """
    state = {key: session[key] for key in BACKUP_KEYS if key in session}
    state.setdefault("cycle_loaded", False)
    if isinstance(state.get("challenge_state"), dict):
        state["challenge_state"] = {k: v for k, v in state["challenge_state"].items()
                                    if k not in {"billing_preview", "manual_started", "assisted_started"}}
    _validate(state)
    result = json.dumps({"format": "utilix-synthetic-session", "version": VERSION,
                         "state": _encode(state)}, ensure_ascii=False,
                        allow_nan=False, separators=(",", ":")).encode("utf-8")
    if len(result) > MAX_BACKUP_BYTES:
        raise ValueError("Session is too large to export.")
    return result


def read_backup(content):
    """Validate backup bytes and return a new state dictionary, without side effects."""
    if not isinstance(content, (bytes, bytearray)) or len(content) > MAX_BACKUP_BYTES:
        raise ValueError("Choose a Utilix backup smaller than 16 MB.")
    try:
        raw = json.loads(content.decode("utf-8"))
        if not isinstance(raw, dict) or set(raw) != {"format", "version", "state"}:
            raise ValueError("Not a Utilix session backup.")
        if raw["format"] != "utilix-synthetic-session" or raw["version"] != VERSION:
            raise ValueError("Unsupported Utilix backup version.")
        return _validate(_decode(raw["state"]))
    except (UnicodeDecodeError, json.JSONDecodeError, RecursionError, TypeError, KeyError) as exc:
        raise ValueError("The backup is not valid Utilix JSON.") from exc
