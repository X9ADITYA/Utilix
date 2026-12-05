"""Portable synthetic session backups preserve state without executing code."""

import json

import pandas as pd
import pytest

from data.generate_data import generate
from engine.detect import detect_exceptions
from engine.knowledge import load_knowledge
from engine.persistence import MAX_BACKUP_BYTES, make_backup, read_backup


@pytest.fixture
def session():
    data = generate(n_accounts=100, seed=42, write_csv=False)
    exceptions = detect_exceptions(data["readings"], data["customers"], data["meters"],
                                   load_knowledge(), "2026-11")
    return {"cycle_loaded": True, "readings": data["readings"], "customers": data["customers"],
            "meters": data["meters"], "exceptions": exceptions, "decision_log": [{"note": "checked"}],
            "selected_exception_id": exceptions.iloc[0]["exception_id"],
            "challenge_cycle": {"readings": data["readings"], "truth": data["truth"], "exceptions": exceptions},
            "challenge_state": {"seed": 7, "manual_started": 100.0, "billing_preview": pd.DataFrame()},
            "learn_state": {"shadow_results": []}, "role_shadow": {"step": 2, "reason": "Check evidence"},
            "chat_history": ["private chat"], "GEMINI_API_KEY": "must not be exported"}


def test_round_trip_includes_cycle_and_excludes_sensitive_and_stale_state(session):
    backup = make_backup(session)
    assert b"must not be exported" not in backup and b"private chat" not in backup
    restored = read_backup(backup)
    assert restored["cycle_loaded"] is True
    assert restored["selected_exception_id"] == session["selected_exception_id"]
    assert restored["role_shadow"]["reason"] == "Check evidence"
    assert restored["decision_log"] == [{"note": "checked"}]
    assert "manual_started" not in restored["challenge_state"]
    assert "billing_preview" not in restored["challenge_state"]
    pd.testing.assert_frame_equal(restored["readings"], session["readings"], check_dtype=False)
    pd.testing.assert_frame_equal(restored["exceptions"], session["exceptions"], check_dtype=False)
    assert len(restored["challenge_cycle"]["truth"]) == len(session["challenge_cycle"]["truth"])


@pytest.mark.parametrize("bad", [b"not json", b"{}", b'[]', b'\xff'])
def test_invalid_backups_are_rejected(bad):
    with pytest.raises(ValueError):
        read_backup(bad)


def test_oversized_backup_is_rejected():
    with pytest.raises(ValueError, match="16 MB"):
        read_backup(b'x' * (MAX_BACKUP_BYTES + 1))


def test_unsupported_version_and_missing_cycle_data_are_rejected(session):
    payload = json.loads(make_backup(session))
    payload["version"] = 999
    with pytest.raises(ValueError, match="version"):
        read_backup(json.dumps(payload).encode())
    payload["version"] = 1
    del payload["state"]["readings"]
    with pytest.raises(ValueError, match="readings"):
        read_backup(json.dumps(payload).encode())


def test_empty_learning_session_can_round_trip():
    restored = read_backup(make_backup({"cycle_loaded": False, "role_shadow": {"step": 1}}))
    assert restored == {"cycle_loaded": False, "role_shadow": {"step": 1}}
