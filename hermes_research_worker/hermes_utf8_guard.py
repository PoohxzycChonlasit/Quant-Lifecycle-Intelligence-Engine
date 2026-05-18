"""
hermes_utf8_guard.py — UTF-8 / CP874 encoding guard for Hermes Research Worker.

Thai text written on Windows systems may be stored as CP874 (Thai Windows code page)
and then mis-decoded as UTF-8, producing mojibake. These helpers detect and attempt
to repair that scenario.

All functions are fail-soft: they return the original text on any error rather than
raising, so callers never need to handle encoding exceptions from this module.
"""

import codecs


def detect_thai_mojibake(text: str) -> bool:
    """
    Return True if `text` looks like CP874-as-UTF-8 mojibake.

    Heuristic: presence of the replacement character (U+FFFD) or a run of
    Latin-1 supplement characters (U+0080–U+00FF) that corresponds to the
    CP874 byte range for Thai script (0xA0–0xFF).
    """
    if not isinstance(text, str):
        return False
    try:
        if "�" in text:
            return True
        # Count characters in the Latin-1 supplement range
        suspicious = sum(1 for ch in text if "" <= ch <= "ÿ")
        # If more than 10 % of non-ASCII chars are in that range, flag it
        non_ascii = sum(1 for ch in text if ord(ch) > 127)
        if non_ascii > 0 and suspicious / non_ascii > 0.10:
            return True
    except Exception:
        pass
    return False


def repair_cp874_mojibake(text: str) -> str:
    """
    Attempt to repair CP874-as-Latin-1 mojibake.

    Strategy: encode the string back to Latin-1 bytes (reversing the first
    mis-decode), then decode those bytes as CP874.
    Returns the original string unchanged if the repair fails.
    """
    if not isinstance(text, str):
        return text
    try:
        raw_bytes = text.encode("latin-1")
        return raw_bytes.decode("cp874")
    except Exception:
        return text


def guard_text(text: str) -> str:
    """
    Convenience wrapper: detect mojibake and repair if found.

    Returns the best-effort clean string; never raises.
    """
    if not isinstance(text, str):
        return text
    try:
        if detect_thai_mojibake(text):
            return repair_cp874_mojibake(text)
    except Exception:
        pass
    return text
