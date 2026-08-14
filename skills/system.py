"""
Skill: system-level controls — volume, lock screen, sleep, shutdown.

Shutdown/restart are guarded behind a confirmation word ("confirm") so a
misheard command can't accidentally power off your laptop.
"""

import ctypes
import subprocess
from skills.registry import register


@register(r"\block\s+(the\s+)?(screen|computer|laptop|pc)\b", description="'lock the screen' — locks Windows")
def lock_screen(match, text):
    ctypes.windll.user32.LockWorkStation()
    return "Locking the screen."


@register(r"\b(go to sleep|sleep mode|put.*to sleep)\b", description="'go to sleep' — sleeps the laptop")
def sleep_pc(match, text):
    subprocess.run("rundll32.exe powrprof.dll,SetSuspendState 0,1,0", shell=True)
    return "Going to sleep."


@register(r"\bshut\s*down\b.*\bconfirm\b", description="'shut down ... confirm' — shuts down the PC")
def shutdown_pc(match, text):
    subprocess.run("shutdown /s /t 5", shell=True)
    return "Shutting down in 5 seconds."


@register(r"\brestart\b.*\bconfirm\b", description="'restart ... confirm' — restarts the PC")
def restart_pc(match, text):
    subprocess.run("shutdown /r /t 5", shell=True)
    return "Restarting in 5 seconds."


@register(r"\bcancel\s+shutdown\b", description="'cancel shutdown' — aborts a pending shutdown/restart")
def cancel_shutdown(match, text):
    subprocess.run("shutdown /a", shell=True)
    return "Shutdown cancelled."


@register(r"\bset\s+volume\s+to\s+(\d{1,3})", description="'set volume to <0-100>'")
def set_volume(match, text):
    level = max(0, min(100, int(match.group(1))))
    # Uses nircmd if installed (small free utility) — see README for setup.
    # Falls back to a friendly message if it's not installed.
    result = subprocess.run(
        f"nircmd.exe setsysvolume {int(level * 655.35)}",
        shell=True, capture_output=True,
    )
    if result.returncode != 0:
        return (
            "Volume control needs the free 'nircmd' utility on your PATH — "
            "see the README for the one-time setup."
        )
    return f"Volume set to {level}%."


@register(r"\bmute\b", description="'mute' — mutes system audio (needs nircmd)")
def mute(match, text):
    subprocess.run("nircmd.exe mutesysvolume 1", shell=True)
    return "Muted."


@register(r"\bunmute\b", description="'unmute' — unmutes system audio (needs nircmd)")
def unmute(match, text):
    subprocess.run("nircmd.exe mutesysvolume 0", shell=True)
    return "Unmuted."
