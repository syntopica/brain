"""The public lint command checks a synthetic wiki without changing it."""

import json
from pathlib import Path

import pytest
from pytest import CaptureFixture

from tests.fixtures.make_data_directory import make_data_directory
from tools.index.brain_lint import brain_lint
from tools.index.invalid_syntopica_config_error import InvalidSyntopicaConfigError
from tools.index.load_syntopica_config import load_syntopica_config


def test_lint_accepts_coherent_wiki_without_writing_graph(tmp_path: Path) -> None:
    root = make_data_directory(tmp_path)
    config = load_syntopica_config(root, {})
    before = config.index.read_text()
    assert brain_lint(config) == 0
    assert config.index.read_text() == before
    assert not config.index.with_name("graph.html").exists()


def test_lint_rejects_dangling_links(tmp_path: Path) -> None:
    root = make_data_directory(
        tmp_path, {"notes/a.md": "---\nsummary: Example\n---\n[[notes/absent]]\n"}
    )
    assert brain_lint(load_syntopica_config(root, {})) == 1


def test_lint_rejects_stale_index(tmp_path: Path) -> None:
    root = make_data_directory(tmp_path)
    config = load_syntopica_config(root, {})
    config.index.write_text("stale\n")
    assert brain_lint(config) == 1


def test_lint_rejects_a_page_without_frontmatter(tmp_path: Path) -> None:
    root = make_data_directory(tmp_path, {"notes/a.md": "No frontmatter here.\n"})
    assert brain_lint(load_syntopica_config(root, {})) == 1


def test_lint_rejects_a_filename_that_is_not_kebab_case(tmp_path: Path) -> None:
    root = make_data_directory(
        tmp_path,
        {
            "notes/Bad_Name.md": (
                "---\ntitle: Bad\ntype: note\nupdated: 2026-01-01\n"
                "summary: A page with a bad name.\n---\n"
            )
        },
    )
    assert brain_lint(load_syntopica_config(root, {})) == 1


def test_lint_rejects_a_page_without_a_summary(tmp_path: Path) -> None:
    root = make_data_directory(
        tmp_path, {"notes/a.md": "---\ntitle: A\ntype: note\nupdated: 2026-01-01\n---\n"}
    )
    assert brain_lint(load_syntopica_config(root, {})) == 1


GOOD = "---\ntitle: A\ntype: note\nupdated: 2026-01-01\nsummary: A page.\n---\n"


def _declare_shared(root: Path, shared: str) -> None:
    path = root / "syntopica.config.json"
    document = json.loads(path.read_text())
    document["brain"]["shared"] = [shared]
    path.write_text(json.dumps(document))


def test_lint_rejects_a_bare_link_to_no_page(tmp_path: Path, capsys: CaptureFixture[str]) -> None:
    root = make_data_directory(tmp_path, {"notes/a.md": GOOD + "[[absent]] cites [[S1]]\n"})
    assert brain_lint(load_syntopica_config(root, {})) == 1
    assert "dangling: notes/a -> [[absent]]" in capsys.readouterr().out


def test_lint_lists_a_shared_page_link_apart_without_failing(
    tmp_path: Path, capsys: CaptureFixture[str]
) -> None:
    root = make_data_directory(
        tmp_path,
        {"notes/a.md": GOOD + "[[b]]\n", "shared/team/notes/b.md": GOOD + "[[access-map]]\n"},
    )
    _declare_shared(root, "brain/shared/team")
    assert brain_lint(load_syntopica_config(root, {})) == 0
    assert capsys.readouterr().out.splitlines() == [
        "unresolved in shared brain: shared/team/notes/b -> [[access-map]]",
        "lint: 2 pages, 0 issues, 1 unresolved in shared pages",
    ]


def test_a_shared_root_cannot_contain_the_instance_index(tmp_path: Path) -> None:
    root = make_data_directory(tmp_path, {"notes/a.md": GOOD + "[[absent]]\n"})
    _declare_shared(root, ".")
    with pytest.raises(InvalidSyntopicaConfigError, match=r"brain\.shared"):
        load_syntopica_config(root, {})
