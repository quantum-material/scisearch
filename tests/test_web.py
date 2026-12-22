from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from scisearch.service import ApplicationService
from scisearch.storage import JsonStorage


def test_web_workflow(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    storage = tmp_path / "index.json"

    monkeypatch.setenv("SCISEARCH_STORAGE", str(storage))

    document = tmp_path / "article.txt"
    document.write_text(
        "Raman spectroscopy",
        encoding="utf-8",
    )

    project_root = Path(__file__).resolve().parents[1]
    app_path = project_root / "src" / "scisearch" / "web.py"

    app = AppTest.from_file(app_path, default_timeout=10).run()

    assert not app.exception

    # Add document through the sidebar
    app.sidebar.text_input[0].set_value(str(document))

    add_button = next(
        button for button in app.sidebar.button if button.label == "Add document"
    )

    add_button.click().run()

    assert not app.exception
    assert not app.error

    # Verify persistent storage
    service = ApplicationService(JsonStorage(storage))
    assert len(service.list_documents()) == 1

    # Search through the main page
    search_input = next(
        widget for widget in app.text_input if widget.label == "Search query"
    )

    search_input.set_value("raman")

    search_button = next(button for button in app.button if button.label == "Search")

    search_button.click().run()

    assert not app.exception
    assert not app.error

    assert any(heading.value == "Found 1 document(s)" for heading in app.subheader)
