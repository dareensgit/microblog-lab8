"""Small helper functions."""


def truncate(text, limit=40):
    """Shorten text to `limit` characters, adding '...' when it was cut."""
    if limit < 4:
        raise ValueError("limit must be at least 4")
    if len(text) <= limit:
        return text
    return text[: limit - 3].rstrip() + "..."


def word_count(text):
    """Count whitespace separated words."""
    return len(text.split())
