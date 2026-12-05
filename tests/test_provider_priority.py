"""Runware is preferred; a failure must still allow Gemini to respond."""
from engine import llm


def test_runware_first_and_gemini_fallback(monkeypatch):
    monkeypatch.setenv("RUNWARE_API_KEY", "test-runware")
    monkeypatch.setenv("GEMINI_API_KEY", "test-gemini")
    calls = []
    monkeypatch.setattr(llm, "_generate_runware", lambda *args: calls.append("Runware") or "Runware answer")
    monkeypatch.setattr(llm, "_generate_gemini", lambda *args: calls.append("Gemini") or "Gemini answer")
    assert llm.configured_provider() == "Runware"
    assert llm.generate("system", "question") == "Runware answer"
    assert calls == ["Runware"] and llm.last_provider() == "Runware"
    calls.clear()
    monkeypatch.setattr(llm, "_generate_runware", lambda *args: calls.append("Runware") or None)
    assert llm.generate("system", "question") == "Gemini answer"
    assert calls == ["Runware", "Gemini"] and llm.last_provider() == "Gemini"
