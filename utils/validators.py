import re


def normalize_phone(text: str) -> str | None:
    cleaned = re.sub(r"[^\d+]", "", text or "")

    if cleaned.startswith("+998"):
        rest = cleaned[4:]
    elif cleaned.startswith("998"):
        rest = cleaned[3:]
    elif cleaned.startswith("0") and len(cleaned) == 10:
        rest = cleaned[1:]
    else:
        rest = cleaned

    if len(rest) == 9 and rest.isdigit():
        return "+998" + rest
    return None


def parse_age(text: str) -> int | None:
    text = (text or "").strip()
    if not text.isdigit():
        return None
    age = int(text)
    if 14 <= age <= 80:
        return age
    return None
