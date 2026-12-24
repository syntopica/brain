"""A page directory that is absent, a file, or the home of the index itself."""

import json
import shutil
from pathlib import Path
from unittest.mock import patch

import pytest

from tests.fixtures.make_data_directory import make_data_directory
from tools.graph.build import main as graph_main
from tools.index.brain_cli import brain_cli
from tools.index.build import main as index_main
from tools.index.doctor_report import doctor_report

GOOD = "---\ntitle: A\ntype: note\nupdated: 2026-01-01\nsummary: A page.\n---\n"


@pytest.fixture
def unmounted(tmp_path: Path) -> Path:
    root = make_data_directory(tmp_path, {"notes/a.md": GOOD, "team/b.md": GOOD})
    shutil.rmtree(root / "brain/team")
    return root


@pytest.mark.parametrize("arguments", [[], ["--check"]])
def test_index_keeps_the_map_when_a_directory_is_gone(
    unmounted: Path, capsys: pytest.CaptureFixture[str], arguments: list[str]
) -> None:
    before = (unmounted / "brain/index.md").read_text(encoding="utf-8")
    assert "[[team/b]]" in before
    assert index_main(["--data", str(unmounted), *arguments]) == 1
    assert "page directory does not exist: team" in capsys.readouterr().err
    assert (unmounted / "brain/index.md").read_text(encoding="utf-8") == before


def test_lint_fails_on_a_directory_that_is_gone(
    unmounted: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert brain_cli(["--data", str(unmounted), "lint"]) == 1
    assert "missing: page directory team does not exist" in capsys.readouterr().out
    assert brain_cli(["--data", str(unmounted), "lint", "--json"]) == 0
    issues = json.loads(capsys.readouterr().out)["issues"]
    assert issues == [{"page": "team", "code": "page_directory_missing"}]


def test_graph_and_find_name_a_directory_that_is_gone(
    unmounted: Path, capfd: pytest.CaptureFixture[str]
) -> None:
    assert graph_main(["--data", str(unmounted), "--json"]) == 0
    printed = capfd.readouterr()
    assert "page directory does not exist: team" in printed.err
    assert [node["id"] for node in json.loads(printed.out)["nodes"]] == ["notes/a"]
    assert brain_cli(["--data", str(unmounted), "find", "--json", "page"]) == 0
    printed = capfd.readouterr()
    assert "page directory does not exist: team" in printed.err
    assert len(json.loads(printed.out)["hits"]) == 1


def _configure(root: Path, pages: list[str], index: str) -> None:
    overlay = {"brain": {"pages": pages, "index": index}}
    (root / "syntopica.local.json").write_text(json.dumps(overlay), encoding="utf-8")


@pytest.mark.parametrize(
    ("directory", "index"), [("brain/notes", "brain/notes/index.md"), ("brain", "brain/index.md")]
)
def test_an_index_inside_a_page_directory_is_not_a_page(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], directory: str, index: str
) -> None:
    root = make_data_directory(tmp_path, {"notes/a.md": GOOD})
    (root / directory / "a.md").write_text(GOOD, encoding="utf-8")
    _configure(root, [directory], index)
    for _ in range(2):
        assert index_main(["--data", str(root)]) == 0
        assert capsys.readouterr().out == "index.md: 1 pages\n"
    assert "[[index]]" not in (root / index).read_text(encoding="utf-8")
    assert brain_cli(["--data", str(root), "lint"]) == 0
    capsys.readouterr()
    assert graph_main(["--data", str(root), "--json"]) == 0
    assert [node["id"] for node in json.loads(capsys.readouterr().out)["nodes"]] == ["./a"]
    assert brain_cli(["--data", str(root), "page", "--json", "--id", "./index"]) == 1


def test_lint_and_graph_give_a_page_the_same_id(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = make_data_directory(tmp_path, {"notes/a.md": GOOD})
    (root / "brain/b.md").write_text("no frontmatter\n", encoding="utf-8")
    _configure(root, ["brain"], "brain/index.md")
    assert brain_cli(["--data", str(root), "lint", "--json"]) == 0
    assert json.loads(capsys.readouterr().out)["issues"] == [
        {"page": "./b", "code": "frontmatter_unclosed"}
    ]


def test_doctor_names_a_path_of_the_wrong_kind(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = make_data_directory(tmp_path, {"notes/a.md": GOOD})
    (root / "brain/file").write_text("not a directory", encoding="utf-8")
    (root / "brain/map").mkdir()
    _configure(root, ["brain/file"], "brain/map")
    with patch("tools.index.doctor_executables.required_executables", return_value=()):
        assert doctor_report(root, {}) == 1
    assert (
        "FAIL paths: 2 of the wrong kind (brain/file is not a directory, brain/map is not a file)"
    ) in capsys.readouterr().out


def test_index_says_the_configured_index_is_a_directory(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = make_data_directory(tmp_path, {"notes/a.md": GOOD})
    (root / "brain/map").mkdir()
    _configure(root, ["brain/notes"], "brain/map")
    assert index_main(["--data", str(root)]) == 1
    assert "is a directory, not a file" in capsys.readouterr().err


def test_a_directory_configured_twice_is_one_section(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = make_data_directory(tmp_path, {"notes/a.md": GOOD})
    _configure(root, ["brain/notes", "./brain/notes"], "brain/index.md")
    assert index_main(["--data", str(root)]) == 0
    assert capsys.readouterr().out == "index.md: 1 pages\n"


def test_a_page_configured_as_the_index_is_not_overwritten(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = make_data_directory(tmp_path, {"notes/a.md": GOOD})
    _configure(root, ["brain/notes"], "brain/notes/a.md")
    assert index_main(["--data", str(root)]) == 1
    assert "not overwritten" in capsys.readouterr().err
    assert (root / "brain/notes/a.md").read_text(encoding="utf-8") == GOOD
