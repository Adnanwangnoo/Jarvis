"""
Skill: open websites and run web searches in your default browser.
"""

import webbrowser
from skills.registry import register

SITES = {
    "youtube": "https://youtube.com",
    "gmail": "https://mail.google.com",
    "github": "https://github.com",
    "linkedin": "https://linkedin.com",
    "google": "https://google.com",
    "chatgpt": "https://chat.openai.com",
    "claude": "https://claude.ai",
}


@register(r"\bsearch(?: the web)? for (.+)", description="'search for <query>' — web search")
def web_search(match, text):
    query = match.group(1).strip()
    webbrowser.open(f"https://www.google.com/search?q={query.replace(' ', '+')}")
    return f"Searching for {query}."


@register(r"\bgo to\s+(.+)", description="'go to <site>' — opens a website")
def go_to_site(match, text):
    name = match.group(1).strip().lower()
    if name in SITES:
        webbrowser.open(SITES[name])
        return f"Opening {name}."
    # if it already looks like a URL, just open it
    if "." in name:
        url = name if name.startswith("http") else f"https://{name}"
        webbrowser.open(url)
        return f"Opening {url}."
    return f"I don't know the site '{name}' — add it to SITES in skills/web.py."
