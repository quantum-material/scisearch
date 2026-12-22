from pathlib import Path

import pytest

from scisearch.full_scan import full_scan_search
from scisearch.index import InvertedIndex
from scisearch.models import Document
from scisearch.search import SearchService


@pytest.fixture
def documents() -> list[Document]:
    return [
        Document(
            id=1,
            title="Article 1",
            text="Raman spectroscopy of zirconia",
            path=Path("article1.txt"),
            content_hash="hash1",
        ),
        Document(
            id=2,
            title="Article 2",
            text="Raman analysis of ceramics",
            path=Path("article2.txt"),
            content_hash="hash2",
        ),
        Document(
            id=3,
            title="Article 3",
            text="XRD analysis of zirconia",
            path=Path("article3.txt"),
            content_hash="hash3",
        ),
    ]


@pytest.fixture
def index(documents: list[Document]) -> InvertedIndex:
    index = InvertedIndex()

    for document in documents:
        index.add_document(document)

    return index


@pytest.fixture
def search_service(index: InvertedIndex) -> SearchService:
    return SearchService(index)


def test_single_word_search(
    search_service: SearchService,
) -> None:
    result = search_service.search("raman")

    assert result == [1, 2]


def test_and_search(
    search_service: SearchService,
) -> None:
    result = search_service.search("raman zirconia", mode="AND")

    assert result == [1]


def test_or_search(
    search_service: SearchService,
) -> None:
    result = search_service.search("raman zirconia", mode="OR")

    assert result == [1, 2, 3]


@pytest.mark.parametrize(
    "query, mode, expected",
    [
        ("raman", "OR", [1, 2]),
        ("raman analysis zirconia", "AND", []),
        ("raman analysis zirconia", "OR", [1, 2, 3]),
        ("python", "AND", []),
        ("python", "OR", []),
        ("raman python", "AND", []),
        ("raman python", "OR", [1, 2]),
        ("RAMAN", "AND", [1, 2]),
        ("Raman, zirconia!", "AND", [1]),
        ("raman raman", "AND", [1, 2]),
        ("raman raman", "OR", [1, 2]),
        ("", "AND", []),
        ("", "OR", []),
        ("   ", "AND", []),
        ("!!!", "AND", []),
        ("raman zirconia", "or", [1, 2, 3]),
        ("raman zirconia", " and ", [1]),
    ],
    ids=[
        "single_word_or",
        "multiple_words_and",
        "multiple_words_or",
        "unknown_word_and",
        "unknown_word_or",
        "partially_matching_and",
        "partially_matching_or",
        "case_insensitive",
        "punctuation",
        "repeated_words_and",
        "repeated_words_or",
        "empty_query_and",
        "empty_query_or",
        "whitespace_query",
        "punctuation_only",
        "lowercase_mode",
        "whitespace_in_mode",
    ],
)
def test_search_cases(
    search_service: SearchService,
    documents: list[Document],
    query: str,
    mode: str,
    expected: list[int],
) -> None:
    indexed_result = search_service.search(query, mode)

    scan_result = full_scan_search(documents, query, mode)

    assert indexed_result == expected
    assert scan_result == expected
    assert indexed_result == scan_result


@pytest.mark.parametrize(
    "mode",
    ["XOR", "NOT", "", "invalid"],
)
def test_invalid_search_mode(
    search_service: SearchService,
    mode: str,
) -> None:
    with pytest.raises(ValueError, match="Invalid search mode"):
        search_service.search("raman", mode)


def test_search_result_order(
    documents: list[Document],
) -> None:
    index = InvertedIndex()

    for document in reversed(documents):
        index.add_document(document)

    service = SearchService(index)

    result = service.search("raman zirconia", mode="OR")

    assert result == [1, 2, 3]


@pytest.mark.parametrize("mode", ["AND", "OR"])
def test_search_does_not_modify_index(
    search_service: SearchService,
    index: InvertedIndex,
    mode: str,
) -> None:
    raman_before = index.get_postings("raman")
    zirconia_before = index.get_postings("zirconia")

    search_service.search("raman zirconia", mode=mode)

    assert index.get_postings("raman") == raman_before
    assert index.get_postings("zirconia") == zirconia_before


def test_search_after_add_document(
    search_service: SearchService,
    index: InvertedIndex,
) -> None:
    document = Document(
        id=4,
        title="Article 4",
        text="Raman spectroscopy of alumina",
        path=Path("article4.txt"),
        content_hash="hash4",
    )

    assert search_service.search("raman") == [1, 2]

    index.add_document(document)

    assert search_service.search("raman") == [1, 2, 4]


def test_search_after_remove_document(
    search_service: SearchService,
    index: InvertedIndex,
) -> None:
    assert search_service.search("raman") == [1, 2]

    index.remove_document(1)

    assert search_service.search("raman") == [2]
    assert search_service.search("zirconia") == [3]


def test_search_after_update_document(
    search_service: SearchService,
    index: InvertedIndex,
) -> None:
    updated_document = Document(
        id=1,
        title="Article 1",
        text="Machine learning for materials science",
        path=Path("article1.txt"),
        content_hash="new_hash1",
    )

    assert search_service.search("raman") == [1, 2]
    assert search_service.search("zirconia") == [1, 3]
    assert search_service.search("machine learning") == []

    index.update_document(updated_document)

    assert search_service.search("raman") == [2]
    assert search_service.search("zirconia") == [3]
    assert search_service.search("machine learning") == [1]


@pytest.mark.parametrize("mode", ["AND", "OR"])
def test_full_scan_empty_collection(mode: str) -> None:
    assert full_scan_search([], "raman", mode) == []


@pytest.mark.parametrize("mode", ["XOR", "NOT", "", "invalid"])
def test_full_scan_invalid_mode(
    documents: list[Document],
    mode: str,
) -> None:
    with pytest.raises(ValueError, match="Invalid search mode"):
        full_scan_search(documents, "raman", mode)


def test_full_scan_result_order(
    documents: list[Document],
) -> None:
    result = full_scan_search(
        list(reversed(documents)),
        "raman zirconia",
        mode="OR",
    )

    assert result == [1, 2, 3]
