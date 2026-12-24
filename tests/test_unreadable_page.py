"""One page nobody can decode is a finding, and never stops the other pages."""

import json
from pathlib import Path

import pytest

from tests.fixtures.make_data_directory import make_data_directory
from tools.graph.build import main as graph_main
from tools.index.brain_cli import brain_cli
from tools.index.build import main as index_main

GOOD = "---\ntitle: A\ntype: note\nupdated: 2026-01-01\nsummary: A page.\n---\n"


@pytest.fixture
def instance(tmp_path: Path) -> Path:
    root = make_data_directory(tmp_path, {"notes/good.md": GOOD, "notes/other.md": GOOD})
    (root / "brain/notes/latin.md").write_bytes((GOOD + "caf\u00e9").encode("latin-1"))
    (root / "brain/notes/folder.md").mkdir()
    (root / "brain/notes/gone.md").symlink_to(root / "absent")
    return root


def test_lint_names_the_page_and_reads_the_others(
    instance: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert brain_cli(["--data", str(instance), "lint", "--json"]) == 0
    document = json.loads(capsys.readouterr().out)
    assert document["pageCount"] == 2
    assert document["issues"] == [{"page": "notes/latin", "code": "page_unreadable"}]


def test_index_lists_the_others_and_says_what_it_left_out(
    instance: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert index_main(["--data", str(instance)]) == 0
    printed = capsys.readouterr()
    assert "unreadable, left out: notes/latin" in printed.err
    index = (instance / "brain/index.md").read_text(encoding="utf-8")
    assert "[[notes/good]]" in index
    assert "[[notes/other]]" in index
    assert "latin" not in index
    assert "index.md: 2 pages" in printed.out


def test_graph_draws_the_others(instance: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert index_main(["--data", str(instance)]) == 0
    assert graph_main(["--data", str(instance), "--no-html"]) == 0
    printed = capsys.readouterr().out
    assert "pages 2 " in printed
    assert "links nowhere" not in printed


def test_a_byte_order_mark_is_not_an_unclosed_frontmatter(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = make_data_directory(tmp_path, {"notes/good.md": GOOD})
    (root / "brain/notes/marked.md").write_text(GOOD, encoding="utf-8-sig")
    assert index_main(["--data", str(root)]) == 0
    capsys.readouterr()
    assert brain_cli(["--data", str(root), "lint", "--json"]) == 0
    assert json.loads(capsys.readouterr().out)["issues"] == []
    assert "[[notes/marked]] \u2014 A page." in (root / "brain/index.md").read_text(
        encoding="utf-8"
    )
