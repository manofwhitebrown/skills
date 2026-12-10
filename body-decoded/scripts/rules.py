#!/usr/bin/env python3
"""Small rule constants shared by build_carousel.py, strategy.py and qa_export.py so the three never drift apart."""
import re

# Slide types whose picture carries meaning that a generated caption cannot describe: a human-written `alt` is mandatory.
ALT_REQUIRED_TYPES = ("map", "spotlight", "art", "compare")

# Text that is not alt text. Matched against the whole stripped value, case-insensitive.
PLACEHOLDER_ALT = re.compile(r"^\s*(todo|tbd|fixme|n/?a|none|alt( text)?|image|picture|photo|slide( \d+)?|diagram|figure|lorem.*|\.+|-+)\s*\.?\s*$", re.I)


def hand_alt(slide):
    """The slide's hand-written alt text, stripped; '' when absent, blank, non-string or a placeholder."""
    a = slide.get("alt")
    if not isinstance(a, str):
        return ""
    a = a.strip()
    return "" if (not a or PLACEHOLDER_ALT.match(a)) else a


def alt_problem(slide):
    """None if the slide meets the hand-written alt rule, else a short reason."""
    if slide.get("type") not in ALT_REQUIRED_TYPES:
        return None
    raw = slide.get("alt")
    if raw is None or (isinstance(raw, str) and not raw.strip()):
        return "has no hand-written `alt`"
    if not hand_alt(slide):
        return f"has a placeholder or non-text `alt` ({str(raw)[:30]!r})"
    return None
