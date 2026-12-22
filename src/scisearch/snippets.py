import re

from scisearch.tokenizer import tokenize


def generate_snippet(
    text: str,
    query: str,
    max_length: int = 160,
) -> str:
    if max_length <= 0:
        raise ValueError("max_length must be positive")

    if not text:
        return ""

    query_tokens = set(tokenize(query))

    match_position = 0

    for match in re.finditer(r"\w+", text):
        word_tokens = set(tokenize(match.group()))

        if not query_tokens.isdisjoint(word_tokens):
            match_position = match.start()
            break

    start = max(0, match_position - max_length // 2)
    start = min(start, max(0, len(text) - max_length))
    end = min(len(text), start + max_length)

    snippet = text[start:end]

    if start > 0:
        snippet = "..." + snippet

    if end < len(text):
        snippet += "..."

    return snippet
