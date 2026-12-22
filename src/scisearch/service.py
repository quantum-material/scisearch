import logging
from pathlib import Path

from scisearch.index import InvertedIndex
from scisearch.loader import load_document
from scisearch.models import Document, SearchResult
from scisearch.results import build_search_result
from scisearch.search import SearchService
from scisearch.storage import JsonStorage

logger = logging.getLogger(__name__)


class ApplicationService:
    """Coordinate document management, indexing and search."""

    def __init__(self, storage: JsonStorage) -> None:
        self._storage = storage
        self._documents, self._index = storage.load()
        self._search = SearchService(self._index)

    def _save(self) -> None:
        self._storage.save(self._documents, self._index)

    def add_document(self, path: Path) -> Document:
        path = path.resolve()

        for document in self._documents.values():
            if document.path == path:
                raise ValueError(f"Document already exists: {path}")

        document_id = max(self._documents, default=0) + 1
        document = load_document(path, document_id)

        self._index.add_document(document)
        self._documents[document_id] = document

        self._save()

        logger.info("Added document %s", document_id)

        return document

    def remove_document(self, document_id: int) -> None:
        if document_id not in self._documents:
            raise KeyError(f"Document {document_id} not found")

        self._index.remove_document(document_id)
        del self._documents[document_id]

        self._save()

        logger.info("Removed document %s", document_id)

    def list_documents(self) -> list[Document]:
        return sorted(
            self._documents.values(),
            key=lambda document: document.id,
        )

    def search(
        self,
        query: str,
        mode: str = "AND",
    ) -> list[SearchResult]:
        document_ids = self._search.search(query, mode)

        results = [
            build_search_result(self._documents[document_id], query)
            for document_id in document_ids
        ]

        logger.info(
            "Search completed: mode=%s, results=%s",
            mode,
            len(results),
        )

        return results

    def refresh(self) -> tuple[int, int]:
        """Update modified documents and remove missing files."""
        updated = 0
        removed = 0

        for document in self.list_documents():
            try:
                current = load_document(document.path, document.id)
            except FileNotFoundError:
                self._index.remove_document(document.id)
                del self._documents[document.id]
                removed += 1
                continue

            if current.content_hash != document.content_hash:
                self._index.update_document(current)
                self._documents[document.id] = current
                updated += 1

        self._save()

        logger.info(
            "Refresh completed: updated=%s, removed=%s",
            updated,
            removed,
        )

        return updated, removed

    def build_index(self) -> None:
        """Rebuild the index from all stored documents."""
        index = InvertedIndex()

        for document in self._documents.values():
            index.add_document(document)

        self._index = index
        self._search = SearchService(index)

        self._save()

        logger.info(
            "Index rebuilt: documents=%s",
            len(self._documents),
        )
