"""
Jarvis — personal voice assistant.

Loop:
  1. Listen on the mic for "jarvis, <command>"
  2. Try to match the command against a registered skill (apps, system,
     web, files, smart_home)
  3. If no skill matches, send it to the AI brain for an open-ended answer
  4. Speak the response

Run:
    python main.py

Say "jarvis, help" to hear what skills are loaded.
Say "jarvis, stop listening" to exit.
"""

import config  # noqa: F401  (loads .env as a side effect — must run first)

import speech_recognition as sr

from core.listener import listen_for_command, calibrate
from core.speaker import say
from core.brain import ask
from skills.registry import find_and_run, list_skills

# Import skill modules so their @register decorators run and populate the registry.
# Order matters: find_and_run() uses the FIRST matching pattern, so more specific
# skills (files, smart_home, system) are imported before the catch-all apps skill.
import skills.files          # noqa: F401
import skills.smart_home      # noqa: F401
import skills.system           # noqa: F401
import skills.web               # noqa: F401
import skills.apps               # noqa: F401  (generic "open <anything>" — keep last)

EXIT_PHRASES = {"stop listening", "go to sleep now", "shut down jarvis", "exit"}


def handle_command(command):
    if command in EXIT_PHRASES:
        say("Going offline. Just restart me when you need me.")
        return False  # signals main loop to stop

    if command in ("help", "what can you do"):
        skills_desc = list_skills()
        say("Here's what I can do: " + "; ".join(skills_desc[:6]) + ", and more.")
        return True

    if command == "":
        say("Yes?")
        return True

    response = find_and_run(command)
    if response is None:
        response = ask(command)  # fall back to AI brain

    say(response)
    return True


def main():
    recognizer = sr.Recognizer()
    microphone = sr.Microphone()

    print("Calibrating for background noise...")
    calibrate(recognizer, microphone)
    print("Ready. Say 'Jarvis' followed by a command.")
    say("Jarvis online.")

    running = True
    while running:
        command = listen_for_command(recognizer, microphone)
        if command is None:
            continue  # didn't hear the wake word, or heard nothing — keep listening
        running = handle_command(command)


if __name__ == "__main__":
    main()
