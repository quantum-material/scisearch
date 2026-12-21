import re
import unicodedata


def tokenize(text: str) -> list[str]:
    """Normalize text and extract lowercase Unicode word tokens."""
    normalized = unicodedata.normalize("NFKC", text)
    normalized = normalized.lower()
    tokens = re.findall(r"\w+", normalized)
    return tokens
