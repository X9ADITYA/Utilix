"""Tests for sourced offline Ask Utilix answers."""

from engine.copilot import GUIDE_TITLES, answer, build_index
from engine.knowledge import load_knowledge


def _disable_llm(monkeypatch):
    """Ensure answers use only local knowledge."""
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)


def test_index_includes_guides_example_and_glossary_terms():
    """Index guide titles, S3, and glossary terms under guide-title sources."""
    knowledge = load_knowledge()
    index = build_index(knowledge)

    assert set(GUIDE_TITLES).issubset({chunk["source"] for chunk in index})
    for term in ("Rollover", "Zero usage", "Field re-read", "Hold bill"):
        assert any(
            chunk["source"] in GUIDE_TITLES and term.lower() in chunk["text"].lower()
            for chunk in index
        )
    assert any(
        chunk["source"] == GUIDE_TITLES[1]
        and "Worked example: a register rollover" in chunk["text"]
        and "215 units" in chunk["text"]
        for chunk in index
    )


def test_missing_and_zero_answer_has_action_billing_and_sources(monkeypatch):
    """Explain the distinction, checks, and billing treatment without an API."""
    _disable_llm(monkeypatch)
    result = answer(
        "What's the difference between missing and zero usage?",
        load_knowledge(),
    )
    text = result["answer"].lower()

    assert "missing" in text and "no reading arrived" in text
    assert "zero usage" in text and "reading arrived" in text
    assert "communications" in text and "field re-read" in text
    assert "vacant" in text and "stuck" in text
    assert "held" in text and "billed as read" in text
    assert result["sources"] == [GUIDE_TITLES[0]]
    assert "Sources: " + GUIDE_TITLES[0] in result["answer"]
    assert result["used_llm"] is False


def test_field_reread_answer_covers_requested_cases(monkeypatch):
    """Give field re-read triggers and billing effect with all guide sources."""
    _disable_llm(monkeypatch)
    result = answer("When should I request a field re-read?", load_knowledge())
    text = result["answer"].lower()

    assert "communications" in text
    assert "unexplained" in text
    assert "entry" in text
    assert "repeated" in text
    assert "stuck" in text
    assert "hold the bill until the re-read result arrives" in text
    assert result["sources"] == list(GUIDE_TITLES)
    assert result["answer"].endswith("Sources: " + ", ".join(GUIDE_TITLES))
    assert result["used_llm"] is False


def test_rollover_and_first_check_questions_still_work(monkeypatch):
    """Keep rollover and first-check questions useful and guide-sourced."""
    _disable_llm(monkeypatch)
    knowledge = load_knowledge()
    rollover = answer("What is a rollover?", knowledge)
    first_check = answer("What should I check first?", knowledge)

    assert "rollover" in rollover["answer"].lower()
    assert "corrected" in rollover["answer"].lower()
    assert "Sources: " + GUIDE_TITLES[1] in rollover["answer"]
    assert "meter id" in first_check["answer"].lower()
    assert first_check["sources"] == list(GUIDE_TITLES)
