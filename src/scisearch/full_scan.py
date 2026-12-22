from scisearch.models import Document
from scisearch.tokenizer import tokenize


def full_scan_search(
    documents: list[Document],
    query: str,
    mode: str = "AND",
) -> list[int]:
    mode = mode.strip().upper()

    if mode not in {"AND", "OR"}:
        raise ValueError(f"Invalid search mode: {mode}")

    query_tokens = set(tokenize(query))

    if not query_tokens:
        return []

    result: list[int] = []

    for document in documents:
        document_tokens = set(tokenize(document.text))

        if mode == "AND":
            if query_tokens.issubset(document_tokens):
                result.append(document.id)

        else:
            if not query_tokens.isdisjoint(document_tokens):
                result.append(document.id)

    return sorted(result)
