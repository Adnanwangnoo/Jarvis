"""
Skill: open common applications by name.

Add more apps by adding entries to APP_PATHS. For Start-Menu-registered apps,
the app's own command name usually works (e.g. "notepad", "calc", "explorer").
For anything else, use the full path to the .exe.
"""

import subprocess
from skills.registry import register

# Map spoken name -> the command Windows uses to launch it.
# Add your own apps here as you go.
APP_PATHS = {
    "notepad": "notepad.exe",
    "calculator": "calc.exe",
    "calc": "calc.exe",
    "explorer": "explorer.exe",
    "file explorer": "explorer.exe",
    "chrome": "chrome.exe",
    "google chrome": "chrome.exe",
    "edge": "msedge.exe",
    "word": "winword.exe",
    "excel": "excel.exe",
    "vscode": "code.exe",
    "vs code": "code.exe",
    "spotify": "spotify.exe",
    "task manager": "taskmgr.exe",
    "settings": "start ms-settings:",
    "control panel": "control.exe",
}


@register(r"\bopen\s+(.+)", description="'open <app>' — launches an application")
def open_app(match, text):
    name = match.group(1).strip().lower()

    # exact match first
    if name in APP_PATHS:
        return _launch(APP_PATHS[name], name)

    # loose match — e.g. "open google chrome browser" still finds "chrome"
    for known_name, path in APP_PATHS.items():
        if known_name in name:
            return _launch(path, known_name)

    return (
        f"I don't know an app called '{name}' yet. "
        f"Add it to APP_PATHS in skills/apps.py and I'll remember it."
    )


def _launch(command, friendly_name):
    try:
        if command.startswith("start "):
            subprocess.Popen(command, shell=True)
        else:
            subprocess.Popen(command, shell=True)
        return f"Opening {friendly_name}."
    except Exception as e:
        return f"Couldn't open {friendly_name}: {e}"
