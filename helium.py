"""Pinned Google Gemini Helium reader for Recall Relay."""

import json
import os
from urllib.error import HTTPError
from urllib.request import Request, urlopen

MODEL = "google/gemini-helium"
ENDPOINT = "google-ai-studio"
PROVIDER = "Google AI Studio"
SETTINGS = {
    "model": MODEL,
    "temperature": 0,
    "max_tokens": 1024,
    "reasoning": {"effort": "low", "exclude": True},
    "provider": {
        "only": [ENDPOINT],
        "allow_fallbacks": False,
        "require_parameters": True,
    },
}
PROFILE = {
    "backend": "openrouter",
    "settings": SETTINGS,
    "prompt": "relay-v1",
    "source_bytes": 16000,
}


def credential():
    key = os.environ.get("OPENROUTER_API_KEY") or os.environ.get("OPEN_ROUTER")
    if not key or not key.startswith("sk-or-"):
        raise ValueError("Set OPENROUTER_API_KEY to an OpenRouter key")
    return key


def answer(prompt, key):
    payload = {**SETTINGS, "messages": [{"role": "user", "content": prompt}]}
    req = Request(
        "https://openrouter.ai/api/v1/chat/completions",
        json.dumps(payload).encode(),
        {"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
    )
    try:
        with urlopen(req, timeout=120) as response:
            data = json.load(response)
    except HTTPError as exc:
        raise RuntimeError(f"Gemini Helium request failed (HTTP {exc.code})") from None
    if data.get("model") != MODEL or data.get("provider") != PROVIDER:
        raise ValueError("OpenRouter returned a different model or provider")
    choices = data.get("choices") or []
    content = choices[0].get("message", {}).get("content") if choices else None
    if not isinstance(content, str) or not content.strip():
        raise ValueError("Gemini Helium returned no answer")
    return {
        "model": MODEL,
        "profile": PROFILE,
        "answer": content,
        "provider": PROVIDER,
        "stop": choices[0].get("finish_reason"),
        "usage": data.get("usage", {}),
        "request_id": data.get("id"),
    }
