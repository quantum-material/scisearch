from scisearch.models import Document
from scisearch.tokenizer import tokenize


class InvertedIndex:
    def __init__(self) -> None:
        self._index: dict[str, set[int]] = {}
        self._forward_index: dict[int, set[str]] = {}

    def add_document(self, document: Document) -> None:
        if document.id in self._forward_index:
            raise ValueError(f"Document {document.id} already exists")

        tokens = set(tokenize(document.text))

        for token in tokens:
            if token not in self._index:
                self._index[token] = set()

            self._index[token].add(document.id)

        self._forward_index[document.id] = tokens

    def get_postings(self, token: str) -> set[int]:
        return self._index.get(token, set()).copy()

    def remove_document(self, document_id: int) -> None:
        if document_id not in self._forward_index:
            return

        tokens = self._forward_index[document_id]

        for token in tokens:
            self._index[token].discard(document_id)

            if not self._index[token]:
                del self._index[token]

        del self._forward_index[document_id]

    def update_document(self, document: Document) -> None:
        if document.id not in self._forward_index:
            raise KeyError(f"Document {document.id} not found")

        self.remove_document(document.id)
        self.add_document(document)
