import re

MAX_INPUT_CHARS = 20000


def validate_english_text(text: str):
    if not isinstance(text, str) or not text.strip():
        return False, "Please enter a message before generating audio."
    if len(text) > MAX_INPUT_CHARS:
        return (
            False,
            f"Your message is too long. Maximum length is {MAX_INPUT_CHARS:,} characters.",
        )
    # Reject common non-Latin scripts; this is a practical input check,
    # not a full language detector.
    if re.search(r"[\u0600-\u06FF\u0900-\u097F\u4E00-\u9FFF]", text):
        return (
            False,
            "Please enter the original message in English. "
            "The selected language is used for the translated output.",
        )
    return True, ""


def split_text(text: str, max_chars: int = 4500):
    """Split text at paragraph/sentence boundaries without exceeding max_chars."""
    if not isinstance(text, str):
        raise TypeError("text must be a string")
    if not isinstance(max_chars, int) or max_chars <= 0:
        raise ValueError("max_chars must be a positive integer")

    text = text.strip()
    if not text:
        return []
    if len(text) <= max_chars:
        return [text]

    units = re.split(r"(?<=[.!?])\s+|\n+", text)
    chunks = []
    current = ""

    for unit in units:
        unit = unit.strip()
        if not unit:
            continue

        while len(unit) > max_chars:
            if current:
                chunks.append(current)
                current = ""
            cut = unit.rfind(" ", 0, max_chars + 1)
            if cut <= 0:
                cut = max_chars
            chunks.append(unit[:cut].strip())
            unit = unit[cut:].strip()

        candidate = f"{current} {unit}".strip()
        if current and len(candidate) > max_chars:
            chunks.append(current)
            current = unit
        else:
            current = candidate

    if current:
        chunks.append(current)
    return chunks
