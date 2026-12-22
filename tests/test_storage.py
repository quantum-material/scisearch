from pathlib import Path

from scisearch.index import InvertedIndex
from scisearch.models import Document
from scisearch.search import SearchService
from scisearch.storage import JsonStorage


def test_storage_roundtrip(tmp_path: Path) -> None:
    document = Document(
        id=1,
        title="Zirconia",
        text="Raman spectroscopy of ZrO₂",
        path=tmp_path / "article.txt",
        content_hash="hash1",
    )

    index = InvertedIndex()
    index.add_document(document)

    storage = JsonStorage(tmp_path / "index.json")
    storage.save({1: document}, index)

    restored_documents, restored_index = storage.load()

    assert restored_documents == {1: document}
    assert restored_index.to_dict() == index.to_dict()

    service = SearchService(restored_index)
    assert service.search("raman zro2") == [1]

    restored_index.remove_document(1)
    assert service.search("raman") == []


def test_storage_missing_file(tmp_path: Path) -> None:
    storage = JsonStorage(tmp_path / "missing.json")

    documents, index = storage.load()

    assert documents == {}
    assert index.to_dict() == {}
