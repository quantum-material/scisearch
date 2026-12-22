# Project Self-Review

## Functionality

- Document addition, removal, and listing implemented.
- Persistent inverted index implemented.
- AND/OR Boolean search implemented.
- Deterministic result ordering implemented.
- Modified and deleted document detection implemented.
- Query-dependent snippets implemented.
- CLI and web interfaces implemented.

## Architecture

The application separates domain models, indexing, search algorithms, persistence, application logic, and user interfaces.

Both interfaces reuse the same application service.

## Correctness and invariants

- Document IDs are unique within the current collection.
- Posting lists contain IDs of indexed documents.
- Removing a document removes its index entries.
- Empty posting lists are removed.
- Search operations do not modify the index.
- Search results are returned in deterministic order.
- Indexed search is checked against full-scan search.

## Testing

Unit tests, integration tests, CLI subprocess tests, and a Streamlit AppTest workflow are implemented.

The Streamlit integration test was corrected after identifying path resolution and widget selection issues.

## Performance

A reproducible benchmark compares indexed and full-scan search for 100, 1,000, and 5,000 documents.

The maximum measured speedup was approximately 2408x for the selected synthetic corpus and query.

## Known limitations

The application supports TXT documents and Boolean retrieval only. Concurrent writes, semantic search, relevance ranking, and PDF extraction are outside the current scope.

## Final verification

Before release:

- [ ] All pytest tests pass.
- [ ] Ruff linting passes.
- [ ] Ruff formatting check passes.
- [ ] mypy type checking passes.
- [ ] Both interfaces work with shared storage.
- [ ] GitHub Actions passes.
- [ ] Documentation is complete.
- [ ] No generated storage files or secrets are committed.
- [ ] Release tag is created.