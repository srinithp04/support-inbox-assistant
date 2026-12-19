"""Remove personal identifiers from text destined for output."""

import re


def redact(text: str) -> str:
    # Aadhaar commonly appears as three groups of four digits.
    text = re.sub(r"(?<!\d)\d{4}[ -]?\d{4}[ -]?\d{4}(?!\d)", "[REDACTED ID]", text)
    # Match common international and local phone formats.
    return re.sub(
        r"(?<![\w\d])(?:\+\d{1,3}[ -]?)?(?:\d[ -]?){9}\d(?!\d)",
        "[REDACTED PHONE]", text,
    )
