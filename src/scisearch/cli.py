import argparse
import logging
import os
import sys
from pathlib import Path

from scisearch.service import ApplicationService
from scisearch.storage import JsonStorage

logger = logging.getLogger(__name__)


def create_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="scisearch",
        description="Local scientific document search engine",
    )

    parser.add_argument(
        "--storage",
        type=Path,
        default=Path(os.getenv("SCISEARCH_STORAGE", "data/index.json")),
        help="Path to JSON storage",
    )

    subparsers = parser.add_subparsers(
        dest="command",
        required=True,
    )

    add_parser = subparsers.add_parser("add", help="Add a text document")
    add_parser.add_argument("path", type=Path)

    remove_parser = subparsers.add_parser("remove", help="Remove a document by ID")
    remove_parser.add_argument("id", type=int)

    search_parser = subparsers.add_parser("search", help="Search indexed documents")
    search_parser.add_argument("query")
    search_parser.add_argument(
        "--mode",
        choices=["AND", "OR"],
        default="AND",
        type=str.upper,
    )

    subparsers.add_parser("list", help="List indexed documents")
    subparsers.add_parser("build", help="Rebuild the inverted index")
    subparsers.add_parser("refresh", help="Update modified and remove missing files")

    return parser


def main(argv: list[str] | None = None) -> int:
    logging.basicConfig(
        level=logging.INFO,
        format="%(levelname)s: %(message)s",
        stream=sys.stderr,
    )

    parser = create_parser()
    args = parser.parse_args(argv)

    try:
        service = ApplicationService(JsonStorage(args.storage))

        if args.command == "add":
            document = service.add_document(args.path)
            print(f"Added [{document.id}] {document.title}")

        elif args.command == "remove":
            service.remove_document(args.id)
            print(f"Removed document {args.id}")

        elif args.command == "list":
            documents = service.list_documents()

            if not documents:
                print("No documents indexed.")

            for document in documents:
                print(f"[{document.id}] {document.title} ({document.path})")

        elif args.command == "search":
            results = service.search(args.query, args.mode)

            print(f"Found {len(results)} document(s).")

            for result in results:
                print(f"\n[{result.document_id}] {result.title}")
                print(f"Path: {result.path}")
                print(f"Matched: {', '.join(result.matched_terms)}")
                print(result.snippet)

        elif args.command == "build":
            service.build_index()
            print("Index rebuilt successfully.")

        elif args.command == "refresh":
            updated, removed = service.refresh()
            print(f"Updated: {updated}; removed: {removed}")

        return 0

    except (OSError, ValueError, KeyError) as error:
        logger.error("%s", error)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
