"""
The skill registry — this is what makes Jarvis extensible.

Each skill module calls @register(pattern) on a handler function. When you say
something, main.py checks your text against every registered pattern in order,
and runs the first one that matches. If nothing matches, it falls back to the
AI brain for open-ended chat.

To add a new skill later, you don't touch this file — you just add a new
pattern in one of the skills/*.py files (or a new file).
"""

import re

_SKILLS = []  # list of (compiled_regex, handler_function, description)


def register(pattern, description=""):
    """
    Decorator: registers a handler for a regex pattern.

    Example:
        @register(r"open (chrome|notepad|calculator)")
        def open_app(match, text):
            app_name = match.group(1)
            ...
            return f"Opening {app_name}"
    """
    compiled = re.compile(pattern, re.IGNORECASE)

    def decorator(func):
        _SKILLS.append((compiled, func, description or func.__doc__ or ""))
        return func

    return decorator


def find_and_run(text):
    """
    Tries every registered skill against `text`. Returns the first response
    string it gets back, or None if nothing matched (caller should fall back
    to the AI brain).
    """
    for pattern, handler, _ in _SKILLS:
        match = pattern.search(text)
        if match:
            try:
                return handler(match, text)
            except Exception as e:
                return f"That skill hit an error: {e}"
    return None


def list_skills():
    """Returns descriptions of every registered skill — handy for a 'help' command."""
    return [desc for _, _, desc in _SKILLS if desc]
