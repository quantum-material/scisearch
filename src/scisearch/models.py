from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Document:
    title: str
    text: str
    id: int
    path: Path
    content_hash: str


@dataclass(frozen=True)
class SearchResult:
    document_id: int
    title: str
    path: Path
    snippet: str
    matched_terms: tuple[str, ...]
