"""
Skill: smart home control via Home Assistant's REST API.

Why Home Assistant: it's the one hub that speaks to almost every smart-home
brand (Philips Hue, TP-Link Kasa, Google/Nest, SmartThings, Zigbee devices,
etc.) through a single local API — so this skill works regardless of which
brand of lights/plugs you actually own, as long as they're added to Home
Assistant first.

If you don't use Home Assistant yet:
  1. Install it (easiest: Home Assistant OS on a Raspberry Pi, or run it in
     Docker on this same laptop): https://www.home-assistant.io/installation/
  2. Add your devices there (each integration has its own quick setup).
  3. Create a Long-Lived Access Token: Home Assistant → your profile (bottom
     left) → scroll to "Long-Lived Access Tokens" → Create Token.
  4. Put that token + your HA URL in your .env file (see .env.example).

If you'd rather not run Home Assistant, tell me which specific brand you
have (e.g. TP-Link Kasa, Philips Hue) and I'll swap this file for a
brand-specific skill that talks to it directly instead.
"""

import os
import requests
from skills.registry import register

HA_URL = os.environ.get("HOME_ASSISTANT_URL", "").rstrip("/")
HA_TOKEN = os.environ.get("HOME_ASSISTANT_TOKEN", "")

HEADERS = {
    "Authorization": f"Bearer {HA_TOKEN}",
    "Content-Type": "application/json",
}

# Map spoken device names -> Home Assistant entity IDs.
# Find entity IDs in Home Assistant under Settings -> Devices & Services -> Entities.
DEVICES = {
    "living room lights": "light.living_room",
    "bedroom lights": "light.bedroom",
    "desk lamp": "light.desk_lamp",
    "fan": "switch.fan",
    "tv plug": "switch.tv",
}


def _configured():
    return bool(HA_URL and HA_TOKEN)


def _call_service(domain, service, entity_id):
    resp = requests.post(
        f"{HA_URL}/api/services/{domain}/{service}",
        headers=HEADERS,
        json={"entity_id": entity_id},
        timeout=5,
    )
    resp.raise_for_status()


@register(r"\bturn (on|off)\s+(?:the\s+)?(.+)", description="'turn on/off <device>' — smart home control")
def toggle_device(match, text):
    if not _configured():
        return (
            "Smart home isn't set up yet — add HOME_ASSISTANT_URL and "
            "HOME_ASSISTANT_TOKEN to your .env file. See skills/smart_home.py "
            "for setup steps."
        )

    action = match.group(1).lower()      # "on" or "off"
    name = match.group(2).strip().lower()

    entity_id = DEVICES.get(name)
    if not entity_id:
        return f"I don't know a device called '{name}' — add it to DEVICES in skills/smart_home.py."

    domain = entity_id.split(".")[0]     # "light" or "switch"
    service = "turn_on" if action == "on" else "turn_off"

    try:
        _call_service(domain, service, entity_id)
        return f"Turning {action} {name}."
    except requests.RequestException as e:
        return f"Couldn't reach Home Assistant: {e}"
