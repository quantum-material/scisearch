from scisearch.index import InvertedIndex
from scisearch.tokenizer import tokenize


class SearchService:
    def __init__(self, index: InvertedIndex) -> None:
        self._index = index

    def search(self, query: str, mode: str = "AND") -> list[int]:
        mode = mode.strip().upper()

        if mode not in {"AND", "OR"}:
            raise ValueError(f"Invalid search mode: {mode}")

        tokens = set(tokenize(query))

        if not tokens:
            return []

        postings = [self._index.get_postings(token) for token in tokens]
        result: set[int]

        if mode == "AND":
            postings.sort(key=len)

            result = postings[0]

            if not result:
                return []

            for posting in postings[1:]:
                result &= posting

                if not result:
                    return []

        else:
            result = set()

            for posting in postings:
                result |= posting

        return sorted(result)
