from dataclasses import FrozenInstanceError, replace
from pathlib import Path

import pytest

from scisearch.models import Document, SearchResult


@pytest.fixture
def sample_document() -> Document:
    return Document(
        title="Zirconia ceramics",
        text="Raman spectroscopy of zirconia.",
        id=1,
        path=Path("article.txt"),
        content_hash="abc123",
    )


def test_document_creation(sample_document: Document) -> None:
    assert sample_document.title == "Zirconia ceramics"
    assert sample_document.text == "Raman spectroscopy of zirconia."
    assert sample_document.id == 1
    assert sample_document.path == Path("article.txt")
    assert sample_document.content_hash == "abc123"


def test_document_equality(sample_document: Document) -> None:
    doc1 = sample_document
    doc2 = replace(sample_document)

    assert doc1 == doc2
    assert doc1 is not doc2


def test_document_is_immutable(sample_document: Document) -> None:
    with pytest.raises(FrozenInstanceError):
        sample_document.text = "New text"  # type: ignore[misc]


def test_document_inequality(sample_document: Document) -> None:
    doc1 = sample_document
    doc2 = replace(sample_document, id=2)

    assert doc1 != doc2


def test_search_result_creation() -> None:
    result = SearchResult(
        document_id=1,
        title="Raman spectroscopy",
        path=Path("article.txt"),
        snippet="Raman spectroscopy of zirconia.",
        matched_terms=("raman", "zirconia"),
    )

    assert result.document_id == 1
    assert result.title == "Raman spectroscopy"
    assert result.path == Path("article.txt")
    assert result.snippet == "Raman spectroscopy of zirconia."
    assert result.matched_terms == ("raman", "zirconia")
