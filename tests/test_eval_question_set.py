"""The question set is read when the eval runs, and an unusable one is a message."""

import sys
from pathlib import Path
from unittest.mock import patch

import pytest

from tests.fixtures.make_data_directory import make_data_directory
from tests.tool_paths import TOOLS_ROOT

FIRST_ROW = '[[query]]\nquestion = "a"\nexpected_pages = ["notes/missing"]\n'


@pytest.mark.parametrize(
    ("queries", "message"),
    [
        (None, "Cannot read"),
        ("[[query", "Cannot read"),
        ("", "holds no"),
        ("query = []", "holds no"),
        ("query = 1", "[[query]] tables"),
        ("[[query]]\nexpected_pages = []", "no `question` text in [[query]] number 1"),
        (
            'query = [{question = "a", expected_pages = []}, 42]',
            "[[query]] number 2 must be a table",
        ),
        (
            FIRST_ROW + "[[query]]\nquestion = 42\nexpected_pages = []",
            "no `question` text in [[query]] number 2",
        ),
        (
            FIRST_ROW + '[[query]]\nquestion = "b"',
            "no `expected_pages` list of page ids in [[query]] number 2",
        ),
        (
            FIRST_ROW + '[[query]]\nquestion = "b"\nexpected_pages = "notes/code"',
            "no `expected_pages` list of page ids in [[query]] number 2",
        ),
        (
            FIRST_ROW + '[[query]]\nquestion = "b"\nexpected_pages = ["notes/code", 42]',
            "no `expected_pages` list of page ids in [[query]] number 2",
        ),
    ],
)
def test_an_unusable_question_set_is_a_message(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    queries: str | None,
    message: str,
) -> None:
    monkeypatch.setattr(sys, "path", [str(TOOLS_ROOT / "eval"), *sys.path])
    from tools.eval.run import main

    query_file = tmp_path / "queries.toml"
    if queries is not None:
        query_file.write_text(queries, encoding="utf-8")
    monkeypatch.setenv("SYNTOPICA_EVAL_QUERIES", str(query_file))
    with patch("tools.eval.run.load_pages") as load_pages:
        assert main(["--data", str(make_data_directory(tmp_path))]) == 1
        load_pages.assert_not_called()
    captured = capsys.readouterr()
    assert captured.out == ""
    assert str(query_file) in captured.err
    assert message in captured.err
