import pytest

from scisearch.tokenizer import tokenize


@pytest.mark.parametrize(
    "text, expected_tokens",
    [
        ("Raman spectroscopy", ["raman", "spectroscopy"]),
        ("RAMAN Raman raman", ["raman", "raman", "raman"]),
        ("Hello, world!", ["hello", "world"]),
        ("", []),
        ("   ", []),
        ("!?., ", []),
        ("ZrO2 ceramics", ["zro2", "ceramics"]),
        ("Диоксид циркония", ["диоксид", "циркония"]),
        ("532 nm", ["532", "nm"]),
        ("X-ray diffraction", ["x", "ray", "diffraction"]),
        ("ZrO₂ ceramics", ["zro2", "ceramics"]),
        ("Al₂O₃", ["al2o3"]),
        ("α-phase", ["α", "phase"]),
        ("ﬁlm", ["film"]),
    ],
    ids=[
        "regular",
        "case_insensitive",
        "punctuation",
        "empty",
        "whitespace",
        "punctuation_only",
        "chemical_formula",
        "cyrillic",
        "numbers",
        "hyphenated",
        "subscript_formula",
        "multiple_subscripts",
        "greek_letters",
        "ligature",
    ],
)
def test_tokenize(
    text: str,
    expected_tokens: list[str],
) -> None:
    tokens = tokenize(text)
    assert tokens == expected_tokens
