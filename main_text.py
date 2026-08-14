"""
Text-mode Jarvis — same brain and skills as main.py, but you type instead of
talk and it prints instead of speaking. Useful for:
  - Testing skill logic before setting up the microphone
  - Debugging without a webcam/mic in the room
  - Recording a clean terminal demo

Run:
    python main_text.py
"""

import config  # noqa: F401

from skills.registry import find_and_run, list_skills
from core.brain import ask

# Order matters: more specific skills first, generic "open <anything>" last.
import skills.files          # noqa: F401
import skills.smart_home      # noqa: F401
import skills.system           # noqa: F401
import skills.web               # noqa: F401
import skills.apps               # noqa: F401


def main():
    print("Jarvis (text mode). Type 'help' to see skills, 'exit' to quit.\n")
    while True:
        command = input("You: ").strip().lower()
        if command == "exit":
            print("Jarvis: Going offline.")
            break
        if command == "help":
            print("Jarvis: " + "; ".join(list_skills()))
            continue

        response = find_and_run(command)
        if response is None:
            response = ask(command)
        print(f"Jarvis: {response}")


if __name__ == "__main__":
    main()
