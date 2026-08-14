"""
Text -> voice, using Windows' native SAPI speech engine directly via pywin32.
Runs on a background thread so it doesn't conflict with the microphone's
audio setup, which is what was causing silent playback before.
"""

import threading
import pythoncom
import win32com.client


def _speak_sync(text):
    pythoncom.CoInitialize()
    try:
        speaker = win32com.client.Dispatch("SAPI.SpVoice")
        speaker.Rate = 2
        speaker.Volume = 100
        speaker.Speak(text)
    finally:
        pythoncom.CoUninitialize()


def say(text):
    print(f"Jarvis: {text}")
    t = threading.Thread(target=_speak_sync, args=(text,))
    t.start()
    t.join()