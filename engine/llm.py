"""Optional, timeout-bounded calls to supported language model APIs."""

import json
import os
from urllib.request import Request, urlopen


def generate(system, prompt, max_tokens=300):
    """Generate text when a provider key exists; otherwise return None."""
    anthropic_key = os.getenv("ANTHROPIC_API_KEY")
    openai_key = os.getenv("OPENAI_API_KEY")
    if not anthropic_key and not openai_key:
        return None
    try:
        if anthropic_key:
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
