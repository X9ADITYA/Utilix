"""Smoke tests for the initial Utilix scaffold."""

from engine.ui import money, severity_badge, status_badge


def test_money_formats_rupees_with_grouping():
    assert money(12345) == "₹12,345"


def test_badges_escape_labels_and_include_them():
    assert "&lt;High&gt;" in severity_badge("<High>")
    assert "Pending" in status_badge("Pending")
