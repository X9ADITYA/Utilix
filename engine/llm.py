"""Optional, timeout-bounded calls to supported language model APIs."""

import json
import os
from urllib.request import Request, urlopen
from contextvars import ContextVar


_last_provider = ContextVar("last_llm_provider", default=None)

GEMINI_MODEL = "gemini-3.5-flash-lite"


def configured_provider():
    """Return the preferred hosted provider name, if one has a key."""
    for name, key_var in (
        ("Runware", "RUNWARE_API_KEY"),
        ("Gemini", "GEMINI_API_KEY"),
        ("Anthropic", "ANTHROPIC_API_KEY"),
        ("OpenAI", "OPENAI_API_KEY"),
    ):
        if os.getenv(key_var):
            return name
    return None


def _generate_gemini(api_key, system, prompt, max_tokens):
    body = {
        "systemInstruction": {"parts": [{"text": system}]},
        "contents": [{"role": "user", "parts": [{"text": prompt}]}],
        "generationConfig": {
            "maxOutputTokens": int(max_tokens),
            "thinkingConfig": {"thinkingLevel": "MINIMAL"},
        },
    }
    request = Request(
        f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent",
        data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json", "x-goog-api-key": api_key},
        method="POST",
    )
    with urlopen(request, timeout=8) as response:
        result = json.loads(response.read().decode("utf-8"))
    candidates = result.get("candidates", [])
    if not candidates or candidates[0].get("finishReason") != "STOP":
        return None
    return "".join(
        part.get("text", "")
        for part in candidates[0].get("content", {}).get("parts", [])
        if not part.get("thought")
    ).strip() or None


def last_provider():
    """Return the provider that produced this request's answer."""
    return _last_provider.get()


def _generate_runware(api_key, system, prompt, max_tokens):
    body = {
        "model": os.getenv("RUNWARE_TEXT_MODEL", "google:gemini@3.1-flash-lite"),
        "messages": [{"role": "system", "content": system}, {"role": "user", "content": prompt}],
        "max_tokens": int(max_tokens),
    }
    request = Request(
        "https://api.runware.ai/v1/chat/completions",
        data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"},
        method="POST",
    )
    with urlopen(request, timeout=20) as response:
        result = json.loads(response.read().decode("utf-8"))
    choice = result["choices"][0]
    if choice.get("finish_reason") != "stop":
        return None
    return choice["message"]["content"].strip() or None


def generate(system, prompt, max_tokens=300):
    """Generate text when a provider key exists; otherwise return None."""
    _last_provider.set(None)
    gemini_key = os.getenv("GEMINI_API_KEY")
    runware_key = os.getenv("RUNWARE_API_KEY")
    anthropic_key = os.getenv("ANTHROPIC_API_KEY")
    openai_key = os.getenv("OPENAI_API_KEY")
    if not (gemini_key or runware_key or anthropic_key or openai_key):
        return None
    if runware_key:
        try:
            result = _generate_runware(runware_key, system, prompt, max_tokens)
            if result:
                _last_provider.set("Runware")
                return result
        except Exception:
            pass
    if gemini_key:
        try:
            result = _generate_gemini(gemini_key, system, prompt, max_tokens)
            if result:
                _last_provider.set("Gemini")
                return result
        except Exception:
            pass
    try:
        if anthropic_key:
            _last_provider.set("Anthropic")
            body = json.dumps({
                "model": "claude-3-haiku-20240307",
                "max_tokens": int(max_tokens),
                "system": system,
                "messages": [{"role": "user", "content": prompt}],
            }).encode("utf-8")
            request = Request(
                "https://api.anthropic.com/v1/messages",
                data=body,
                headers={
                    "Content-Type": "application/json",
                    "x-api-key": anthropic_key,
                    "anthropic-version": "2023-06-01",
                },
                method="POST",
            )
            with urlopen(request, timeout=8) as response:
                result = json.loads(response.read().decode("utf-8"))
            return "".join(part.get("text", "") for part in result.get("content", [])) or None

        if not openai_key:
            return None
        _last_provider.set("OpenAI")
        body = json.dumps({
            "model": "gpt-4o-mini",
            "max_tokens": int(max_tokens),
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": prompt},
            ],
        }).encode("utf-8")
        request = Request(
            "https://api.openai.com/v1/chat/completions",
            data=body,
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {openai_key}",
            },
            method="POST",
        )
        with urlopen(request, timeout=8) as response:
            result = json.loads(response.read().decode("utf-8"))
        return result["choices"][0]["message"]["content"].strip() or None
    except Exception:
        return None
