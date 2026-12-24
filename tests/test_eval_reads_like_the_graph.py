"""`eval` and `find` score the pages, links and titles that lint and graph see."""

from pathlib import Path

import pytest

from tests.fixtures.make_data_directory import make_data_directory
from tools.eval.load_pages import load_pages
from tools.find.matching_section import matching_section
from tools.graph.distinct_edges import distinct_edges
from tools.graph.scan_pages import scan_pages

_PAGES = {
    "notes/a.md": "---\ntitle: 'It''s A'\n---\n[[b]], [[notes/c|C]], [[notes/gone]] and [[S1]]\n",
    "notes/b.md": "no frontmatter, [[ then [[notes/a]]\n\n---\n\n| [[c\\|C]] |\n",
    "notes/c.md": "---\ntitle:\n  folded\n  title\n---\n~~~\n[[notes/a]]\n~~~\n",
}


@pytest.fixture
def instance(tmp_path: Path) -> tuple[Path, tuple[Path, ...]]:
    root = make_data_directory(tmp_path, _PAGES) / "brain"
    return root, (root / "notes",)


def test_the_scored_edges_are_the_graph_edges(instance: tuple[Path, tuple[Path, ...]]) -> None:
    scored = {
        (page["id"], target) for page in load_pages(*instance).values() for target in page["links"]
    }
    assert scored == {tuple(edge) for edge in distinct_edges(scan_pages(*instance))}
    assert scored == {
        ("notes/a", "notes/b"),
        ("notes/a", "notes/c"),
        ("notes/b", "notes/a"),
        ("notes/b", "notes/c"),
    }


def test_the_scored_titles_are_the_graph_titles(instance: tuple[Path, tuple[Path, ...]]) -> None:
    titles = {page_id: page["title"] for page_id, page in load_pages(*instance).items()}
    assert titles == {page_id: page["title"] for page_id, page in scan_pages(*instance).items()}
    assert titles == {"notes/a": "It's A", "notes/b": "b", "notes/c": "folded title"}


def test_no_configured_directory_is_not_the_default_sections(tmp_path: Path) -> None:
    root = make_data_directory(tmp_path, {"topics/a.md": "a"}) / "brain"
    assert load_pages(root, ()) == {}
    assert set(load_pages(root)) == {"topics/a"}


def test_a_rule_in_a_page_without_frontmatter_hides_no_heading() -> None:
    text = "## Before\n\n---\n\nthe answer\n\n---\n\nmore\n"
    assert matching_section(text, ["answer"]) == ("## Before", 5, "the answer")


def test_a_line_is_what_an_editor_counts_as_one() -> None:
    assert matching_section("form\x0cfeed\nthe answer\n", ["answer"])[1] == 2
