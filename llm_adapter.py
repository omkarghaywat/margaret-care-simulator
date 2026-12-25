"""Optional, experimental OpenAI-compatible adapter.

The model never writes Margaret's words. It only picks one of the lines below,
none of which agrees to anything, so model text never reaches the student.
"""
from __future__ import annotations

import json
import logging
import os
import re
import urllib.request
from typing import Any

LINES = {
    "cold": "I do feel the cold, dear. That's what bothers me.",
    "privacy": "I don't like being uncovered in front of people.",
    "legs": "My legs aren't very steady today. That worries me.",
    "unsure": "I'm not sure, dear. I haven't made up my mind.",
    "forgot": "Sorry, love, I've lost my thread. What were you saying?",
    "garden": "I used to love my garden. Roses, mostly.",
    "tea": "I was rather hoping for a cup of tea.",
}


def configured() -> bool:
    return bool(os.getenv("LLM_API_KEY") and os.getenv("LLM_MODEL"))


def generate_reply(state: dict[str, Any]) -> str | None:
    """Return an authored line chosen by the model, or None for the local reply."""
    if not configured():
        return None
    # Requests to act are always answered by the local script.
    last = (state["student_messages"] or [""])[-1].lower()
    if re.search(r"\b(?:would you|will you|can you|could you|shall we|can we|are you|how about)\b.*\b(?:shower|wash|bath|now|ready|go|try)\b|\b(?:shall we|let's|come with me)\b", last):
        return None
    model = os.environ["LLM_MODEL"]
    base = os.getenv("LLM_BASE_URL", "https://api.openai.com/v1").rstrip("/")
    endpoint = base if base.endswith("/chat/completions") else f"{base}/chat/completions"
    system = ("You choose the next line of Margaret, a reluctant care-home resident, in a training roleplay. "
              "Pick the line that best answers the student's last message. Reply with its key only.\n"
              + "\n".join(f"{key}: {line}" for key, line in LINES.items()))
    payload = {
        "model": model,
        "messages": [{"role": "developer" if model.startswith("gpt-6") else "system", "content": system}, *state["messages"][:-1][-12:]],
        "max_completion_tokens": 400,
        **({"reasoning_effort": "none"} if model.startswith("gpt-6") else {}),
    }
    request = urllib.request.Request(
        endpoint, data=json.dumps(payload).encode("utf-8"), method="POST",
        headers={"Authorization": f"Bearer {os.environ['LLM_API_KEY']}", "Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(request, timeout=12) as response:
            content = json.loads(response.read().decode("utf-8"))["choices"][0]["message"]["content"]
        return LINES.get(str(content).strip(" \n.\"'`").lower())
    except (OSError, KeyError, IndexError, TypeError, ValueError) as exc:
        logging.warning("LLM call failed, using local reply: %s", exc)
        return None
