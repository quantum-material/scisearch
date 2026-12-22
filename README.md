# SciSearch

SciSearch is a lightweight local search engine for scientific text documents. It demonstrates the fundamental principles of information retrieval, including text preprocessing, inverted indexing, Boolean search, persistent storage, and query-dependent snippet generation.

## Features

- Adding, removing, and listing documents.
- Unicode-aware tokenization.
- Inverted index construction and persistence.
- Multiword Boolean search (AND/OR).
- Deterministic result ordering.
- Query-dependent snippets and matched terms.
- Detection of modified and deleted source documents.
- JSON-based persistent storage.
- Command-line and Streamlit web interfaces.
- Performance comparison with full-scan search.

## Installation

Requirements: Python 3.12 and uv.

```bash
uv sync --locked
```

## Command-line interface

Display available commands:

```bash
uv run scisearch --help
```

Add sample documents:

```bash
uv run scisearch add demo/zirconia.txt
uv run scisearch add demo/alumina.txt
uv run scisearch add demo/composite.txt
```

List indexed documents:

```bash
uv run scisearch list
```

Perform Boolean search:

```bash
uv run scisearch search "raman zirconia" --mode AND
uv run scisearch search "raman alumina" --mode OR
```

Remove a document by ID:

```bash
uv run scisearch remove 1
```

Detect modified or deleted source files:

```bash
uv run scisearch refresh
```

Rebuild the inverted index:

```bash
uv run scisearch build
```

## Web interface

```bash
uv run streamlit run src/scisearch/web.py
```

Open http://localhost:8501 in a browser.

The web interface provides document management, Boolean search, snippets, matched terms, and collection inspection.

Both interfaces use the same application service and persistent storage. Documents added through the CLI can be retrieved through the web interface and vice versa.

## Architecture

```text
CLI              Streamlit
  \                 /
   ApplicationService
      /    |     \
   Loader  |   JsonStorage
           |
      SearchService
           |
      InvertedIndex
           |
        Tokenizer
```

The user interfaces are separated from the application logic and search algorithms.

## Project structure

```text
scisearch/
├── .github/workflows/
│   └── ci.yml
├── demo/
├── src/scisearch/
│   ├── models.py
│   ├── loader.py
│   ├── tokenizer.py
│   ├── index.py
│   ├── search.py
│   ├── full_scan.py
│   ├── snippets.py
│   ├── results.py
│   ├── storage.py
│   ├── service.py
│   ├── cli.py
│   ├── web.py
│   └── benchmark.py
├── tests/
├── .env.example
├── profiling.txt
├── pyproject.toml
├── uv.lock
└── README.md
```

## Search algorithm

Documents are normalized using Unicode NFKC normalization, converted to lowercase, and split into tokens using regular expressions.

The inverted index maps each token to a set of document IDs. A forward index stores the tokens associated with each document and supports efficient removal and updating.

AND queries are evaluated through set intersection, starting with the smallest posting list. OR queries are evaluated through set union. Results are sorted by document ID to ensure deterministic ordering.

## Configuration

The default storage location is `data/index.json`.

A custom location can be specified using the `SCISEARCH_STORAGE` environment variable.

PowerShell:

```powershell
$env:SCISEARCH_STORAGE = "data/index.json"
```

Linux/macOS:

```bash
export SCISEARCH_STORAGE="data/index.json"
```

The `.env.example` file documents the available configuration. Environment variables must be set explicitly; the application does not automatically load `.env` files.

## Testing and code quality

```bash
uv run pytest -q
uv run ruff check .
uv run ruff format --check .
uv run mypy src tests
```

The test suite covers:

- Document loading and validation.
- Tokenization and normalization.
- Index construction, removal, and updates.
- Boolean search and deterministic ordering.
- Empty queries and repeated terms.
- Comparison with full-scan search.
- Persistent storage.
- Modified and deleted documents.
- CLI and Streamlit workflows.

GitHub Actions runs automated quality checks on pushes and pull requests.

## Performance evaluation

Run the reproducible benchmark:

```bash
uv run python -m scisearch.benchmark
```

The benchmark compares indexed search with full-scan search using synthetic document collections of different sizes. Each query is repeated 20 times.

| Documents | Index build (ms) | Indexed search (ms) | Full scan (ms) | Speedup |
|---:|---:|---:|---:|---:|
| 100 | 3.804 | 0.004 | 3.412 | 802.8x |
| 1,000 | 36.282 | 0.016 | 36.224 | 2196.1x |
| 5,000 | 190.284 | 0.074 | 177.708 | 2407.8x |

The results demonstrate the benefit of preprocessing documents before executing repeated search queries.

Profiling with `cProfile` identified repeated tokenization and regular expression matching as the main computational bottlenecks of full-scan search.

The benchmark measures the search algorithms rather than the complete application workflow. Results depend on corpus structure, query selectivity, and hardware.

Detailed profiling output is available in `profiling.txt`.

## Python course concepts

| Concept | Implementation |
|---|---|
| Object-oriented programming | Index, storage, and service classes |
| Composition | Application service combines storage and search components |
| Immutability | Frozen document and search result dataclasses |
| Collections | Dictionaries, sets, lists, and tuples |
| Encapsulation | Internal index structures and defensive copies |
| Algorithms | Set intersection, union, sorting, and full scan |
| Exception handling | File validation and interface error handling |
| Type annotations | Typed functions, classes, and collections |
| Modules and entry points | Package structure and CLI entry point |
| Testing | Unit, integration, and interface tests |
| Logging | Application operations and error reporting |
| Profiling | cProfile and perf_counter |
| Development tools | uv, Ruff, mypy, pytest, Git, GitHub Actions |

## Bug investigation

During development, the Streamlit integration test failed because `AppTest.from_file()` resolved the relative application path against the test directory.

The path was corrected using `pathlib` and `__file__`.

A second issue was caused by selecting interface widgets using positional indices. The test was updated to select sidebar elements explicitly and identify buttons and search fields by their labels.

The corrected integration test successfully verifies document addition, persistent storage, and search results.

## Limitations

- Only UTF-8 TXT documents are supported.
- Search uses exact normalized tokens rather than semantic similarity.
- Relevance ranking, stemming, and phrase search are not implemented.
- Document changes require an explicit refresh operation.
- JSON storage is intended for small local collections and sequential access, not concurrent writers.
- Stored source paths are machine-specific.
- Snippets are based on the first matching term.

## References and acknowledgements

- Manning, Raghavan, and Schütze. Introduction to Information Retrieval: https://nlp.stanford.edu/IR-book/
- Python documentation: https://docs.python.org/3/
- Streamlit documentation: https://docs.streamlit.io/
- pytest documentation: https://docs.pytest.org/
- uv documentation: https://docs.astral.sh/uv/

ChatGPT was used as a development assistant for implementation guidance, debugging, test design, and documentation.

## Author

Natalia Volodina

MSAI Python Course, 2026–2027.