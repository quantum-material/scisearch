import hashlib
from pathlib import Path

from scisearch.models import Document


def load_document(path: Path, document_id: int) -> Document:
    path = path.resolve()

    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")

    if path.is_dir():
        raise IsADirectoryError(f"Expected a file, got a directory: {path}")

    if path.suffix.lower() != ".txt":
        raise ValueError(f"Unsupported file format: {path.suffix}")

    text = path.read_text(encoding="utf-8")
    title = path.stem
    content_hash = hashlib.sha256(text.encode("utf-8")).hexdigest()

    doc = Document(
        title=title, text=text, id=document_id, path=path, content_hash=content_hash
    )

    return doc
