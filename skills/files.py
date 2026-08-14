"""
Skill: open common folders and list their contents by voice.

FOLDER_PATHS uses %USERPROFILE% so it works for any Windows user without
hardcoding a name.
"""

import os
import subprocess
from skills.registry import register

USER = os.environ.get("USERPROFILE", "")

FOLDER_PATHS = {
    "downloads": os.path.join(USER, "Downloads"),
    "documents": os.path.join(USER, "Documents"),
    "desktop": os.path.join(USER, "Desktop"),
    "pictures": os.path.join(USER, "Pictures"),
    "music": os.path.join(USER, "Music"),
}


@register(r"\bopen\s+(?:my\s+)?(downloads|documents|desktop|pictures|music)\s*(folder)?\b",
          description="'open my downloads/documents/desktop/pictures/music'")
def open_folder(match, text):
    name = match.group(1).lower()
    path = FOLDER_PATHS.get(name)
    if path and os.path.exists(path):
        subprocess.Popen(f'explorer "{path}"')
        return f"Opening {name}."
    return f"Couldn't find your {name} folder."


@register(r"\blist\s+(?:files in\s+)?(?:my\s+)?(downloads|documents|desktop)\b",
          description="'list files in my downloads/documents/desktop'")
def list_folder(match, text):
    name = match.group(1).lower()
    path = FOLDER_PATHS.get(name)
    if not path or not os.path.exists(path):
        return f"Couldn't find your {name} folder."
    entries = os.listdir(path)[:15]  # cap so voice output doesn't ramble forever
    if not entries:
        return f"Your {name} folder is empty."
    return f"Top items in {name}: " + ", ".join(entries)
