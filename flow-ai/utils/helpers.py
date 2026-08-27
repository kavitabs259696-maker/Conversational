"""
utils/helpers.py — Shared utility functions for Flow AI
"""

import re


def sanitize_title(title: str, max_length: int = 200) -> str:
    """Strip dangerous characters and truncate a chat title."""
    # Remove control characters
    title = re.sub(r"[\x00-\x1f\x7f]", "", title)
    return title.strip()[:max_length]


def truncate_text(text: str, max_chars: int = 50, ellipsis: str = "...") -> str:
    """Truncate a string with ellipsis."""
    if len(text) <= max_chars:
        return text
    return text[:max_chars] + ellipsis


def safe_get_json_field(data: dict, field: str, default=None):
    """Safely retrieve a field from a dict, returning default if missing/None."""
    value = data.get(field, default)
    return value if value is not None else default
