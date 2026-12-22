import json
from pathlib import Path

from scisearch.index import InvertedIndex
from scisearch.models import Document


class JsonStorage:
    """Persist documents and the inverted index in a JSON file."""

    def __init__(self, path: Path) -> None:
        self.path = path

    def save(
        self,
        documents: dict[int, Document],
        index: InvertedIndex,
    ) -> None:
        data = {
            "documents": [
                {
                    "id": doc.id,
                    "title": doc.title,
                    "text": doc.text,
                    "path": str(doc.path),
                    "content_hash": doc.content_hash,
                }
                for doc in documents.values()
            ],
            "index": index.to_dict(),
        }

        self.path.parent.mkdir(parents=True, exist_ok=True)

        temporary_path = self.path.with_suffix(self.path.suffix + ".tmp")

        temporary_path.write_text(
            json.dumps(data, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

        temporary_path.replace(self.path)

    def load(
        self,
    ) -> tuple[dict[int, Document], InvertedIndex]:
        if not self.path.exists():
            return {}, InvertedIndex()

        data = json.loads(self.path.read_text(encoding="utf-8"))

        documents: dict[int, Document] = {}

        for item in data["documents"]:
            document = Document(
                id=item["id"],
                title=item["title"],
                text=item["text"],
                path=Path(item["path"]),
                content_hash=item["content_hash"],
            )

            documents[document.id] = document

        index = InvertedIndex.from_dict(
            data["index"],
            list(documents),
        )

        return documents, index
