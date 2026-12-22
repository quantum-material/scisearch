from pathlib import Path

import pytest

from scisearch.models import Document, SearchResult
from scisearch.results import build_search_result


@pytest.fixture
def document() -> Document:
    return Document(
        id=1,
        title="Zirconia ceramics",
        text="Raman spectroscopy of ZrO₂ ceramics.",
        path=Path("article.txt"),
        content_hash="hash1",
    )


def test_build_search_result(document: Document) -> None:
    result = build_search_result(document, "raman ceramics")

    assert isinstance(result, SearchResult)
    assert result.document_id == document.id
    assert result.title == document.title
    assert result.path == document.path
    assert result.snippet == document.text
    assert result.matched_terms == ("ceramics", "raman")


@pytest.mark.parametrize(
    "query, expected",
    [
        ("raman", ("raman",)),
        ("raman ceramics", ("ceramics", "raman")),
        ("raman python", ("raman",)),
        ("python", ()),
        ("", ()),
        ("!!!", ()),
        ("raman raman raman", ("raman",)),
        ("RAMAN", ("raman",)),
        ("zro2", ("zro2",)),
        ("ZrO₂", ("zro2",)),
        (
            "zro2 spectroscopy raman ceramics",
            ("ceramics", "raman", "spectroscopy", "zro2"),
        ),
        ("ram", ()),
    ],
    ids=[
        "single_term",
        "multiple_terms",
        "partial_match",
        "no_match",
        "empty_query",
        "punctuation_only",
        "repeated_terms",
        "case_insensitive",
        "normalized_formula",
        "original_formula",
        "alphabetical_order",
        "substring_not_matched",
    ],
)
def test_matched_terms(
    document: Document,
    query: str,
    expected: tuple[str, ...],
) -> None:
    result = build_search_result(document, query)

    assert result.matched_terms == expected


def test_build_result_custom_snippet_length(
    document: Document,
) -> None:
    result = build_search_result(
        document,
        "raman",
        max_length=5,
    )

    assert result.snippet == "Raman..."


def test_build_result_preserves_original_text(
    document: Document,
) -> None:
    result = build_search_result(document, "zro2")

    assert "ZrO₂" in result.snippet
    assert result.matched_terms == ("zro2",)


@pytest.mark.parametrize("max_length", [0, -1])
def test_build_result_invalid_max_length(
    document: Document,
    max_length: int,
) -> None:
    with pytest.raises(ValueError, match="max_length must be positive"):
        build_search_result(document, "raman", max_length)
