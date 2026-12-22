import pytest

from scisearch.snippets import generate_snippet


@pytest.mark.parametrize(
    "text, query, max_length, expected",
    [
        ("Raman spectroscopy", "raman", 160, "Raman spectroscopy"),
        ("", "raman", 160, ""),
        ("Raman spectroscopy", "", 5, "Raman..."),
        ("Raman spectroscopy", "raman", 5, "Raman..."),
        ("Raman spectroscopy", "python", 5, "Raman..."),
        ("aaaa bbbb Raman cccc dddd", "RAMAN", 10, "...bbbb Raman..."),
        ("Raman spectroscopy", "raman", 1, "R..."),
    ],
    ids=[
        "short_text",
        "empty_text",
        "empty_query",
        "match_at_start",
        "no_match",
        "case_insensitive",
        "single_character_window",
    ],
)
def test_generate_snippet(
    text: str,
    query: str,
    max_length: int,
    expected: str,
) -> None:
    result = generate_snippet(text, query, max_length)

    assert result == expected


def test_snippet_match_in_middle() -> None:
    text = "aaaa bbbb Raman cccc dddd"

    result = generate_snippet(text, "raman", max_length=10)

    assert result == "...bbbb Raman..."


def test_snippet_match_at_end() -> None:
    text = "aaaa bbbb cccc Raman"

    result = generate_snippet(text, "raman", max_length=10)

    assert result == "...cccc Raman"


def test_snippet_unicode_normalization() -> None:
    text = "aaaa bbbb ZrO₂ cccc dddd"

    result = generate_snippet(text, "zro2", max_length=10)

    assert "ZrO₂" in result
    assert result.startswith("...")
    assert result.endswith("...")


def test_snippet_does_not_match_substring() -> None:
    text = "aaaa bbbb Raman cccc dddd"

    result = generate_snippet(text, "ram", max_length=5)

    assert result == "aaaa ..."


def test_snippet_uses_first_match() -> None:
    text = "Raman aaaa bbbb cccc Raman"

    result = generate_snippet(text, "raman", max_length=10)

    assert result == "Raman aaaa..."


@pytest.mark.parametrize("max_length", [0, -1, -100])
def test_snippet_invalid_max_length(max_length: int) -> None:
    with pytest.raises(ValueError, match="max_length must be positive"):
        generate_snippet("Raman spectroscopy", "raman", max_length)


def test_snippet_multiple_query_terms() -> None:
    text = "aaaa bbbb Raman cccc zirconia dddd"

    result = generate_snippet(text, "zirconia raman", max_length=10)

    assert result == "...bbbb Raman..."


def test_snippet_punctuation_only_query() -> None:
    text = "Raman spectroscopy"

    result = generate_snippet(text, "!!!", max_length=5)

    assert result == "Raman..."
