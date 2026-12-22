from pathlib import Path

import pytest

from scisearch.service import ApplicationService
from scisearch.storage import JsonStorage


@pytest.fixture
def service(tmp_path: Path) -> ApplicationService:
    return ApplicationService(JsonStorage(tmp_path / "index.json"))


def test_search_workflow(
    service: ApplicationService,
    tmp_path: Path,
) -> None:
    file_a = tmp_path / "a.txt"
    file_b = tmp_path / "b.txt"

    file_a.write_text("Python programming", encoding="utf-8")
    file_b.write_text("Python testing", encoding="utf-8")

    doc_a = service.add_document(file_a)
    doc_b = service.add_document(file_b)

    results = service.search("python testing", "AND")

    assert [result.document_id for result in results] == [doc_b.id]
    assert results[0].snippet == "Python testing"

    results = service.search("python testing", "OR")

    assert [result.document_id for result in results] == [
        doc_a.id,
        doc_b.id,
    ]

    service.remove_document(doc_b.id)

    assert service.search("python testing", "AND") == []
    assert len(service.search("python")) == 1


def test_persistence(tmp_path: Path) -> None:
    storage = JsonStorage(tmp_path / "index.json")

    file = tmp_path / "article.txt"
    file.write_text("Raman spectroscopy", encoding="utf-8")

    first_service = ApplicationService(storage)
    document = first_service.add_document(file)

    second_service = ApplicationService(storage)

    assert second_service.list_documents() == [document]
    assert len(second_service.search("raman")) == 1

    second_service.remove_document(document.id)

    third_service = ApplicationService(storage)

    assert third_service.list_documents() == []
    assert third_service.search("raman") == []


def test_refresh_modified_document(
    service: ApplicationService,
    tmp_path: Path,
) -> None:
    file = tmp_path / "article.txt"
    file.write_text("Raman spectroscopy", encoding="utf-8")

    document = service.add_document(file)

    file.write_text("XRD analysis", encoding="utf-8")

    assert service.refresh() == (1, 0)

    assert service.search("raman") == []
    assert service.search("xrd")[0].document_id == document.id

    assert service.refresh() == (0, 0)


def test_refresh_deleted_document(
    service: ApplicationService,
    tmp_path: Path,
) -> None:
    file = tmp_path / "article.txt"
    file.write_text("Raman spectroscopy", encoding="utf-8")

    service.add_document(file)
    file.unlink()

    assert service.refresh() == (0, 1)
    assert service.search("raman") == []
    assert service.list_documents() == []


def test_duplicate_document(
    service: ApplicationService,
    tmp_path: Path,
) -> None:
    file = tmp_path / "article.txt"
    file.write_text("Raman", encoding="utf-8")

    service.add_document(file)

    with pytest.raises(ValueError, match="already exists"):
        service.add_document(file)

    assert len(service.list_documents()) == 1


def test_missing_file(
    service: ApplicationService,
    tmp_path: Path,
) -> None:
    with pytest.raises(FileNotFoundError):
        service.add_document(tmp_path / "missing.txt")

    assert service.list_documents() == []


def test_remove_unknown_document(
    service: ApplicationService,
) -> None:
    with pytest.raises(KeyError):
        service.remove_document(999)


def test_rebuild_index(
    service: ApplicationService,
    tmp_path: Path,
) -> None:
    file = tmp_path / "article.txt"
    file.write_text("Raman spectroscopy", encoding="utf-8")

    service.add_document(file)

    before = service.search("raman")

    service.build_index()

    assert service.search("raman") == before
