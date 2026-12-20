from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Document:
    title: str
    text: str
    id: int
    path: Path
    content_hash: str
