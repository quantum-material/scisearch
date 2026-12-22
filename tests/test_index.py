from pathlib import Path

import pytest

from scisearch.index import InvertedIndex
from scisearch.models import Document


@pytest.fixture
def sample_index() -> InvertedIndex:
    doc1 = Document(
        id=1,
        title="Raman spectroscopy",
        text="Raman Raman spectroscopy of zirconia",
        path=Path("article1.txt"),
        content_hash="hash1",
    )

    doc2 = Document(
        id=2,
        title="Raman analysis",
        text="Raman analysis of ceramics",
        path=Path("article2.txt"),
        content_hash="hash2",
    )

    index = InvertedIndex()
    index.add_document(doc1)
    index.add_document(doc2)

    return index


def test_empty_index() -> None:
    index = InvertedIndex()
    assert index.get_postings("raman") == set()


def test_shared_token(sample_index: InvertedIndex) -> None:
    assert sample_index.get_postings("raman") == {1, 2}


def test_unique_token(sample_index: InvertedIndex) -> None:
    assert sample_index.get_postings("zirconia") == {1}


def test_unknown_token(sample_index: InvertedIndex) -> None:
    assert sample_index.get_postings("python") == set()


def test_repeated_token() -> None:
    document = Document(
        id=1,
        title="Repeated words",
        text="Raman Raman Raman",
        path=Path("article.txt"),
        content_hash="hash1",
    )

    index = InvertedIndex()
    index.add_document(document)

    assert index.get_postings("raman") == {1}


def test_postings_are_independent(sample_index: InvertedIndex) -> None:
    postings = sample_index.get_postings("raman")
    postings.add(999)

    assert postings == {1, 2, 999}
    assert sample_index.get_postings("raman") == {1, 2}


def test_remove_document(sample_index: InvertedIndex) -> None:
    sample_index.remove_document(document_id=1)

    assert sample_index.get_postings("raman") == {2}


def test_remove_unique_token(sample_index: InvertedIndex) -> None:
    sample_index.remove_document(document_id=1)

    assert sample_index.get_postings("zirconia") == set()


def test_remove_unknown_document(sample_index: InvertedIndex) -> None:
    sample_index.remove_document(document_id=999)

    assert sample_index.get_postings("zirconia") == {1}
    assert sample_index.get_postings("raman") == {1, 2}


def test_remove_all_documents(sample_index: InvertedIndex) -> None:
    sample_index.remove_document(document_id=1)
    sample_index.remove_document(document_id=2)

    assert sample_index.get_postings("zirconia") == set()
    assert sample_index.get_postings("raman") == set()
    assert sample_index.get_postings("ceramics") == set()


def test_remove_document_twice(sample_index: InvertedIndex) -> None:
    sample_index.remove_document(document_id=1)
    sample_index.remove_document(document_id=1)

    assert sample_index.get_postings("zirconia") == set()
    assert sample_index.get_postings("raman") == {2}


def test_add_duplicate_document(sample_index: InvertedIndex) -> None:
    document = Document(
        id=1,
        title="New article",
        text="Machine learning",
        path=Path("new_article.txt"),
        content_hash="hash3",
    )

    with pytest.raises(ValueError, match="already exists"):
        sample_index.add_document(document)

    assert sample_index.get_postings("raman") == {1, 2}
    assert sample_index.get_postings("machine") == set()


def test_add_empty_document() -> None:
    document = Document(
        id=1,
        title="Empty article",
        text="",
        path=Path("empty.txt"),
        content_hash="empty_hash",
    )

    index = InvertedIndex()
    index.add_document(document)

    assert index.get_postings("raman") == set()

    with pytest.raises(ValueError):
        index.add_document(document)

    index.remove_document(1)

    index.add_document(document)


def test_update_document(sample_index: InvertedIndex) -> None:
    document = Document(
        id=1,
        title="Updated article",
        text="Raman analysis of alumina",
        path=Path("article1.txt"),
        content_hash="new_hash",
    )

    sample_index.update_document(document)

    assert sample_index.get_postings("zirconia") == set()
    assert sample_index.get_postings("spectroscopy") == set()
    assert sample_index.get_postings("alumina") == {1}
    assert sample_index.get_postings("raman") == {1, 2}
    assert sample_index.get_postings("analysis") == {1, 2}
    assert sample_index.get_postings("ceramics") == {2}


def test_update_unknown_document(sample_index: InvertedIndex) -> None:
    document = Document(
        id=999,
        title="Unknown article",
        text="Machine learning",
        path=Path("unknown.txt"),
        content_hash="hash999",
    )

    with pytest.raises(KeyError, match="not found"):
        sample_index.update_document(document)

    assert sample_index.get_postings("machine") == set()
    assert sample_index.get_postings("raman") == {1, 2}


def test_update_to_empty_document(sample_index: InvertedIndex) -> None:
    document = Document(
        id=1,
        title="Empty article",
        text="",
        path=Path("article1.txt"),
        content_hash="empty_hash",
    )

    sample_index.update_document(document)

    assert sample_index.get_postings("zirconia") == set()
    assert sample_index.get_postings("spectroscopy") == set()
    assert sample_index.get_postings("raman") == {2}

    with pytest.raises(ValueError, match="already exists"):
        sample_index.add_document(document)


def test_update_unchanged_document(sample_index: InvertedIndex) -> None:
    document = Document(
        id=1,
        title="Raman spectroscopy",
        text="Raman Raman spectroscopy of zirconia",
        path=Path("article1.txt"),
        content_hash="hash1",
    )

    sample_index.update_document(document)

    assert sample_index.get_postings("raman") == {1, 2}
    assert sample_index.get_postings("spectroscopy") == {1}
    assert sample_index.get_postings("zirconia") == {1}
    assert sample_index.get_postings("of") == {1, 2}
    assert sample_index.get_postings("analysis") == {2}
    assert sample_index.get_postings("ceramics") == {2}
