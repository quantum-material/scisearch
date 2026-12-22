from pathlib import Path

import pytest

from scisearch.loader import load_document


@pytest.mark.parametrize(
    "filename, text, expected_title",
    [
        ("article.txt", "Raman spectroscopy of zirconia.", "article"),
        ("empty.txt", "", "empty"),
        ("unicode.txt", "Диоксид циркония ZrO₂, α-Al₂O₃, λ = 532 нм.", "unicode"),
        ("article.TXT", "Raman spectroscopy of zirconia.", "article"),
    ],
    ids=["regular", "empty", "unicode", "uppercase"],
)
def test_load_document(
    tmp_path: Path,
    filename: str,
    text: str,
    expected_title: str,
) -> None:
    file_path = tmp_path / filename
    document_id = 1

    file_path.write_text(text, encoding="utf-8")

    doc = load_document(file_path, document_id)

    assert doc.title == expected_title
    assert doc.text == text
    assert doc.id == document_id
    assert doc.path == file_path.resolve()
    assert len(doc.content_hash) == 64


def test_load_missing_document(tmp_path: Path) -> None:
    file_path = tmp_path / "missing.txt"

    with pytest.raises(FileNotFoundError):
        load_document(file_path, document_id=1)


def test_same_content_same_hash(tmp_path: Path) -> None:
    file1 = tmp_path / "article_1.txt"
    file2 = tmp_path / "article_2.txt"

    text = "Raman spectroscopy of zirconia."

    file1.write_text(text, encoding="utf-8")
    file2.write_text(text, encoding="utf-8")
    doc1 = load_document(file1, document_id=1)
    doc2 = load_document(file2, document_id=2)

    assert doc1.id != doc2.id
    assert doc1.path != doc2.path
    assert doc1.content_hash == doc2.content_hash


def test_modified_content_changes_hash(tmp_path: Path) -> None:
    file_path = tmp_path / "article.txt"
    text1 = "Raman spectroscopy of zirconia."
    document_id = 1

    file_path.write_text(text1, encoding="utf-8")

    doc1 = load_document(file_path, document_id)

    text2 = "Raman spectroscopy of ceria."
    file_path.write_text(text2, encoding="utf-8")

    doc2 = load_document(file_path, document_id)

    assert doc1.path == doc2.path
    assert doc1.id == doc2.id
    assert doc1.text == text1
    assert doc2.text == text2
    assert doc1.content_hash != doc2.content_hash


def test_load_directory(tmp_path: Path) -> None:
    with pytest.raises(IsADirectoryError):
        load_document(tmp_path, document_id=1)


def test_unsupported_format(tmp_path: Path) -> None:
    file_path = tmp_path / "article.pdf"
    text1 = "Raman spectroscopy of zirconia."
    document_id = 1

    file_path.write_text(text1, encoding="utf-8")

    with pytest.raises(ValueError, match="Unsupported file format"):
        load_document(file_path, document_id)


def test_content_hash_value(tmp_path: Path) -> None:
    file_path = tmp_path / "article.txt"
    file_path.write_text("hello", encoding="utf-8")

    doc = load_document(file_path, document_id=1)

    assert doc.content_hash == (
        "2cf24dba5fb0a30e26e83b2ac5b9e29e1b161e5c1fa7425e73043362938b9824"
    )


def test_load_invalid_encoding(tmp_path: Path) -> None:
    file_path = tmp_path / "invalid.txt"
    file_path.write_bytes(b"\xff\xfe")

    with pytest.raises(UnicodeDecodeError):
        load_document(file_path, document_id=1)
