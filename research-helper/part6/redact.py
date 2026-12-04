"""Part 5: privacy-aware logging.
redact() hides secrets and personal details BEFORE any text is written
to a log or trace.

It is a small safety net, not a guarantee: names and unusual formats
can slip through, so we also avoid logging whole prompts."""
import re

PATTERNS = [
    (re.compile(r"sk-[A-Za-z0-9_\-]{8,}"), "[api-key]"),
    (re.compile(r"(?i)bearer\s+[A-Za-z0-9._\-]{8,}"), "[token]"),
    (re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}"), "[email]"),
    (re.compile(r"\b(?:\d[ -]?){13,19}\b"), "[card-number]"),
    (re.compile(r"(?<!\w)\+?\d[\d ()\-]{7,}\d"), "[phone]"),
]


def redact(text):
    if not isinstance(text, str):
        return text
    for pattern, label in PATTERNS:
        text = pattern.sub(label, text)
    return text


def redact_deep(value):
    """Redact every string inside lists, dicts and plain values."""
    if isinstance(value, str):
        return redact(value)
    if isinstance(value, list):
        return [redact_deep(v) for v in value]
    if isinstance(value, dict):
        return {k: redact_deep(v) for k, v in value.items()}
    return value
