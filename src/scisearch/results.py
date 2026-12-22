from scisearch.models import Document, SearchResult
from scisearch.snippets import generate_snippet
from scisearch.tokenizer import tokenize


def build_search_result(
    document: Document,
    query: str,
    max_length: int = 160,
) -> SearchResult:
    """Build a search result from a matching document."""

    query_tokens = set(tokenize(query))
    document_tokens = set(tokenize(document.text))

    matched_terms = tuple(sorted(query_tokens & document_tokens))

    snippet = generate_snippet(document.text, query, max_length)

    return SearchResult(
        document_id=document.id,
        title=document.title,
        path=document.path,
        snippet=snippet,
        matched_terms=matched_terms,
    )
