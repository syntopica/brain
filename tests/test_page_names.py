"""File names no command can print, and names longer than a file can have."""

import json
import os
from pathlib import Path
from unittest.mock import patch

import pytest

from tests.fixtures.make_data_directory import make_data_directory
from tools.graph.build import main as graph_main
from tools.index.brain_cli import brain_cli
from tools.index.build import main as index_main

GOOD = "---\ntitle: A\ntype: note\nupdated: 2026-01-01\nsummary: A page.\n---\n"
LONG = "a" * 300


@pytest.fixture
def instance(tmp_path: Path) -> Path:
    root = make_data_directory(tmp_path, {"notes/good.md": GOOD})
    try:
        Path(os.fsdecode(os.fsencode(root / "brain/notes") + b"/caf\xe9.md")).write_text(GOOD)
    except OSError:
        pytest.skip("this file system refuses names that are not UTF-8")
    return root


def test_a_name_that_is_not_utf8_is_left_out_of_the_index(
    instance: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert index_main(["--data", str(instance)]) == 0
    printed = capsys.readouterr()
    assert "index.md: 1 pages" in printed.out
    assert "not UTF-8, left out: caf\\udce9" in printed.err
    assert "[[notes/good]]" in (instance / "brain/index.md").read_text(encoding="utf-8")
    assert graph_main(["--data", str(instance)]) == 0


def test_a_name_that_is_not_utf8_is_a_lint_finding(
    instance: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert brain_cli(["--data", str(instance), "lint"]) == 1
    assert "filename: notes/caf\\udce9 is not UTF-8" in capsys.readouterr().out
    assert brain_cli(["--data", str(instance), "lint", "--json"]) == 0
    issues = json.loads(capsys.readouterr().out)["issues"]
    assert issues == [{"page": "notes/caf\\udce9", "code": "filename_not_utf8"}]


def test_an_index_that_cannot_be_encoded_leaves_the_old_one(tmp_path: Path) -> None:
    root = make_data_directory(tmp_path, {"notes/good.md": GOOD})
    before = (root / "brain/index.md").read_bytes()
    with (
        patch("tools.index.build.rendered", return_value="\udce9"),
        pytest.raises(UnicodeEncodeError),
    ):
        index_main(["--data", str(root)])
    assert before and (root / "brain/index.md").read_bytes() == before


def test_an_id_longer_than_a_file_name_names_no_page(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = make_data_directory(tmp_path, {"notes/good.md": GOOD})
    assert brain_cli(["--data", str(root), "page", "--json", "--id", f"notes/{LONG}"]) == 1
    assert json.loads(capsys.readouterr().out)["error"] == "page_not_found"


def test_a_link_longer_than_a_file_name_is_dangling(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = make_data_directory(tmp_path, {"notes/good.md": GOOD + f"[[{LONG}]]\n"})
    assert brain_cli(["--data", str(root), "lint"]) == 1
    assert f"dangling: notes/good -> [[{LONG}]]" in capsys.readouterr().out
