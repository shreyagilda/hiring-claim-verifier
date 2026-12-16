import os
import re

import httpx
import trafilatura

from .models import Extraction

CLOSED_PHRASES = (
    "no longer accepting", "position has been filled", "job is closed",
    "this job has expired", "vacancy is closed", "no longer available",
)


def fetch_text(url: str) -> str | None:
    try:
        r = httpx.get(url, timeout=20, follow_redirects=True,
                      headers={"User-Agent": "Mozilla/5.0 (hiring-verifier)"})
        r.raise_for_status()
        return trafilatura.extract(r.text)
    except Exception:
        return None


def heuristic_extract(text: str) -> Extraction:
    low = text.lower()
    if any(p in low for p in CLOSED_PHRASES):
        return Extraction(is_open=False, reason="closed phrase found")
    return Extraction(reason="heuristic: nothing conclusive")


PROMPT = """Extract facts from this job page. Use ONLY what the page states.
If something is not stated, use null. Do not guess.
Return JSON: {{"job_title": str|null, "is_open": bool|null, "posted_date": "YYYY-MM-DD"|null, "reason": str}}

PAGE:
{text}"""


def llm_extract(text: str) -> Extraction:
    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        return heuristic_extract(text)
    model = os.environ.get("GEMINI_MODEL", "gemini-2.0-flash")
    try:
        r = httpx.post(
            f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
            params={"key": key},
            json={
                "contents": [{"parts": [{"text": PROMPT.format(text=text[:12000])}]}],
                "generationConfig": {"responseMimeType": "application/json", "temperature": 0},
            },
            timeout=40,
        )
        r.raise_for_status()
        raw = r.json()["candidates"][0]["content"]["parts"][0]["text"]
        ext = Extraction.model_validate_json(raw)
    except Exception:
        return heuristic_extract(text)
    # Deterministic override: explicit closed phrases always win.
    if heuristic_extract(text).is_open is False:
        ext.is_open = False
    return ext
