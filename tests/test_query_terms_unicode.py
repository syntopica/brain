"""An accented or non-Latin question is searched by its whole words."""

import json
import unicodedata
from pathlib import Path

import pytest

from tests.fixtures.make_data_directory import make_data_directory
from tools.find import build


@pytest.mark.parametrize(
    ("question", "terms"),
    [
        ("a\u00f1o", ["a\u00f1o"]),
        ("\u00bfQu\u00e9 cambi\u00f3?", ["qu\u00e9", "cambi\u00f3"]),
        ("\u00dcber na\u00efve caf\u00e9.", ["\u00fcber", "na\u00efve", "caf\u00e9"]),
        ("\u65e5\u672c\u8a9e", ["\u65e5\u672c\u8a9e"]),
        ("\u041f\u0440\u0438\u0432\u0435\u0442", ["\u043f\u0440\u0438\u0432\u0435\u0442"]),
    ],
)
@pytest.mark.parametrize("form", ["NFC", "NFD"])
def test_a_word_is_not_cut_at_a_letter_outside_ascii(
    question: str, terms: list[str], form: str
) -> None:
    assert build.query_terms(unicodedata.normalize(form, question)) == terms


@pytest.mark.parametrize("page_form", ["NFC", "NFD"])
@pytest.mark.parametrize("query_form", ["NFC", "NFD"])
def test_a_page_is_found_however_either_side_encodes_the_accent(
    tmp_path: Path, capsys, page_form: str, query_form: str
) -> None:
    accented = "---\ntitle: Plan\nsummary: S.\n---\n\nCierre del a\u00f1o.\n"
    pages = {
        "notes/plan.md": unicodedata.normalize(page_form, accented),
        "notes/other.md": "---\ntitle: Other\nsummary: S.\n---\n\nA nave and a cafe.\n",
    }
    root = make_data_directory(tmp_path, pages)
    question = unicodedata.normalize(query_form, "a\u00f1o")
    assert build.main(["--data", str(root), "--json", question]) == 0
    hits = json.loads(capsys.readouterr().out)["hits"]
    assert [(hit["title"], hit["text"]) for hit in hits] == [("Plan", "Cierre del a\u00f1o.")]
