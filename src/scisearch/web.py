import logging
import os
from pathlib import Path

import streamlit as st

from scisearch.service import ApplicationService
from scisearch.storage import JsonStorage

logger = logging.getLogger(__name__)


def main() -> None:
    logging.basicConfig(level=logging.INFO)

    st.set_page_config(
        page_title="SciSearch",
        page_icon="🔎",
        layout="wide",
    )

    st.title("SciSearch")
    st.caption("Local scientific document search engine")

    storage_path = Path(os.getenv("SCISEARCH_STORAGE", "data/index.json"))

    try:
        service = ApplicationService(JsonStorage(storage_path))
    except (OSError, ValueError, KeyError) as error:
        logger.error("%s", error)
        st.error(str(error))
        return

    with st.sidebar:
        st.header("Document management")

        path = st.text_input(
            "Document path",
            placeholder="demo/zirconia.txt",
        )

        if st.button("Add document"):
            try:
                if not path.strip():
                    raise ValueError("Enter a document path")

                document = service.add_document(Path(path))
                st.success(f"Added: {document.title}")

            except (OSError, ValueError, KeyError) as error:
                logger.error("%s", error)
                st.error(str(error))

        if st.button("Refresh documents"):
            try:
                updated, removed = service.refresh()
                st.success(f"Updated: {updated}; removed: {removed}")
            except (OSError, ValueError, KeyError) as error:
                logger.error("%s", error)
                st.error(str(error))

        if st.button("Rebuild index"):
            try:
                service.build_index()
                st.success("Index rebuilt")
            except (OSError, ValueError, KeyError) as error:
                logger.error("%s", error)
                st.error(str(error))

        documents = service.list_documents()

        if documents:
            document_id = st.selectbox(
                "Document to remove",
                options=[doc.id for doc in documents],
            )

            if st.button("Remove document"):
                try:
                    service.remove_document(document_id)
                    st.rerun()
                except (OSError, ValueError, KeyError) as error:
                    logger.error("%s", error)
                    st.error(str(error))

    st.header("Search")

    st.metric(
        "Indexed documents",
        len(service.list_documents()),
    )

    query = st.text_input(
        "Search query",
        placeholder="raman zirconia",
    )

    mode = st.radio(
        "Search mode",
        ["AND", "OR"],
        horizontal=True,
    )

    if st.button("Search", type="primary"):
        try:
            results = service.search(query, mode)

            st.subheader(f"Found {len(results)} document(s)")

            if not results:
                st.info("No matching documents.")

            for result in results:
                with st.container(border=True):
                    st.subheader(result.title)
                    st.caption(f"Document ID: {result.document_id}")
                    st.caption(str(result.path))
                    st.write(result.snippet)
                    st.write("Matched terms: " + ", ".join(result.matched_terms))

        except (OSError, ValueError, KeyError) as error:
            logger.error("%s", error)
            st.error(str(error))

    with st.expander("Indexed collection"):
        for document in service.list_documents():
            st.write(f"[{document.id}] {document.title}")


if __name__ == "__main__":
    main()
