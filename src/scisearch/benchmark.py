import cProfile
import pstats
from pathlib import Path
from time import perf_counter

from scisearch.full_scan import full_scan_search
from scisearch.index import InvertedIndex
from scisearch.models import Document
from scisearch.search import SearchService


def generate_documents(size: int) -> list[Document]:
    documents = []

    for i in range(size):
        text = (
            "Raman spectroscopy and phase transformations in ceramic materials. " * 20
        )

        if i % 10 == 0:
            text += "Zirconia XRD analysis."

        documents.append(
            Document(
                id=i + 1,
                title=f"Document {i + 1}",
                text=text,
                path=Path(f"document_{i + 1}.txt"),
                content_hash=str(i),
            )
        )

    return documents


def benchmark(size: int, repeats: int = 20) -> None:
    documents = generate_documents(size)

    index = InvertedIndex()

    start = perf_counter()

    for document in documents:
        index.add_document(document)

    build_time = perf_counter() - start

    service = SearchService(index)
    query = "raman zirconia"

    start = perf_counter()

    for _ in range(repeats):
        indexed_result = service.search(query)

    indexed_time = (perf_counter() - start) / repeats

    start = perf_counter()

    for _ in range(repeats):
        scan_result = full_scan_search(documents, query)

    scan_time = (perf_counter() - start) / repeats

    assert indexed_result == scan_result

    print(
        f"{size:>8} "
        f"{build_time * 1000:>12.3f} "
        f"{indexed_time * 1000:>12.3f} "
        f"{scan_time * 1000:>12.3f} "
        f"{scan_time / indexed_time:>10.1f}x"
    )


def main() -> None:
    print(
        f"{'Docs':>8} "
        f"{'Build (ms)':>12} "
        f"{'Index (ms)':>12} "
        f"{'Scan (ms)':>12} "
        f"{'Speedup':>11}"
    )

    for size in (100, 1000, 5000):
        benchmark(size)

    print("\nProfiling results for 5000 documents:")

    profiler = cProfile.Profile()
    profiler.enable()

    benchmark(5000)

    profiler.disable()

    pstats.Stats(profiler).sort_stats("cumulative").print_stats(15)


if __name__ == "__main__":
    main()
