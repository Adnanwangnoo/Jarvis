"""
Fallback brain for open-ended chat, using Gemini's free API.
Get a free key at https://aistudio.google.com/apikey
"""

import os

try:
    from google import genai
except ImportError:
    genai = None

API_KEY = os.environ.get("GEMINI_API_KEY", "")
MODEL = "gemini-3.6-flash"

SYSTEM_PROMPT = (
    "You are Jarvis, a concise personal voice assistant running on the user's "
    "own laptop. Keep answers short and conversational — this gets read aloud "
    "by text-to-speech, so avoid long lists, markdown, or code blocks unless "
    "specifically asked. Get straight to the point."
)

_client = None
_last_interaction_id = None


def _get_client():
    global _client
    if _client is None:
        if genai is None:
            raise RuntimeError("Run: pip install google-genai")
        if not API_KEY:
            raise RuntimeError("Set GEMINI_API_KEY in your .env file")
        _client = genai.Client(api_key=API_KEY)
    return _client


def ask(text):
    global _last_interaction_id
    try:
        client = _get_client()
    except RuntimeError as e:
        return f"Brain isn't configured: {e}"

    try:
        interaction = client.interactions.create(
            model=MODEL,
            input=text,
            system_instruction=SYSTEM_PROMPT,
            previous_interaction_id=_last_interaction_id,
        )
        _last_interaction_id = interaction.id
        return interaction.output_text.strip()
    except Exception as e:
        return f"I couldn't reach the AI brain: {e}"