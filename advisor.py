"""Calls the Gemini API. The AI only explains numbers computed in core.py."""
import os
import sys
import time

from google import genai
from google.genai import types

from core import build_facts

# Tried in order. Override the first with the GEMINI_MODEL env var.
MODELS = [
    m for m in [
        os.getenv("GEMINI_MODEL", "gemini-3.8-flash"),
        os.getenv("GEMINI_FALLBACK_MODEL", "gemini-3.5-flash-lite"),
        "gemini-3.5-flash",
        "gemini-2.5-flash",
    ] if m
]
# remove duplicates, keep order
MODELS = list(dict.fromkeys(MODELS))

SYSTEM_PROMPT = """You are a friendly attendance advisor for a college student in India.
Reply in simple Hinglish (Roman script). Keep subject names in English.
Use ONLY the numbers given in the FACTS section. Never calculate or guess numbers yourself.
Keep replies under 80 words. If the student is short on attendance, say so clearly and kindly.
The minimum required attendance is {minimum}%.
Never mention field names like can_miss or must_attend_in_a_row; say it in plain words.
If the question is not about attendance, politely say you can only help with attendance."""

last_error = ""  # the app can show this for debugging


def get_client(api_key: str) -> genai.Client:
    return genai.Client(api_key=api_key, http_options=types.HttpOptions(timeout=30000))


def _log(msg: str):
    print(msg, file=sys.stderr, flush=True)


def ask_advisor(client, question: str, subjects: dict, minimum_percent: int = 75) -> str:
    global last_error
    facts = build_facts(subjects, minimum_percent)
    config = types.GenerateContentConfig(
        system_instruction=SYSTEM_PROMPT.format(minimum=minimum_percent)
    )

    for model in MODELS:
        for attempt in range(2):
            try:
                response = client.models.generate_content(
                    model=model,
                    contents=f"FACTS:\n{facts}\nQUESTION: {question}",
                    config=config,
                )
                if response.text:
                    return response.text
                last_error = f"{model}: empty response"
                _log(f"[{model} attempt {attempt + 1}] empty response")
            except Exception as e:
                text = str(e)
                last_error = f"{model}: {text[:200]}"
                _log(f"[{model} attempt {attempt + 1}] {type(e).__name__}: {text[:300]}")
                # Permanent errors: retrying the same model is pointless.
                if any(code in text for code in ("404", "NOT_FOUND", "400", "INVALID_ARGUMENT")):
                    break
                if any(code in text for code in ("API key", "API_KEY_INVALID", "401", "403", "PERMISSION_DENIED")):
                    return "API key galat hai ya kaam nahi kar rahi. Nayi key banao aur secrets.toml me daalo."
                time.sleep(2 * (attempt + 1))

    return "Abhi server busy hai, thodi der baad try karo."
