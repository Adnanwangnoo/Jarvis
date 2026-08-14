"""
Microphone -> text, using the `speech_recognition` library.

Uses Google's free Web Speech API under the hood for transcription (no API
key needed, just an internet connection).

Wake word: Jarvis only acts on things that start with "jarvis" (case
insensitive) — e.g. "jarvis, open chrome".
"""

import speech_recognition as sr

WAKE_WORD = "jarvis"


def listen_for_command(recognizer, microphone, timeout=6, phrase_time_limit=8):
    with microphone as source:
        try:
            audio = recognizer.listen(source, timeout=timeout, phrase_time_limit=phrase_time_limit)
        except sr.WaitTimeoutError:
            return None

    try:
        text = recognizer.recognize_google(audio).lower()
    except sr.UnknownValueError:
        return None
    except sr.RequestError as e:
        print(f"[listener] Speech recognition service error: {e}")
        return None

    if WAKE_WORD in text:
        idx = text.find(WAKE_WORD) + len(WAKE_WORD)
        command = text[idx:].strip(" ,.")
        return command if command else ""
    return None


def calibrate(recognizer, microphone, duration=1):
    with microphone as source:
        recognizer.adjust_for_ambient_noise(source, duration=duration)