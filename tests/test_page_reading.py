"""Listing, reading and splitting pages, the steps every command shares."""

from pathlib import Path

import pytest

from tools.index.page_files import page_files
from tools.index.read_page_text import read_page_text
from tools.index.split_frontmatter import split_frontmatter
from tools.index.unquoted import unquoted


def test_only_regular_files_inside_the_directory_are_pages(tmp_path: Path) -> None:
    pages = tmp_path / "notes"
    pages.mkdir()
    outside = tmp_path / "outside.md"
    outside.write_text("not in the instance", encoding="utf-8")
    (pages / "b.md").write_text("b", encoding="utf-8")
    (pages / "a.md").write_text("a", encoding="utf-8")
    (pages / "alias.md").symlink_to(pages / "a.md")
    (pages / "folder.md").mkdir()
    (pages / "gone.md").symlink_to(pages / "absent")
    (pages / "leaves.md").symlink_to(outside)
    assert [path.name for path in page_files(pages)] == ["a.md", "alias.md", "b.md"]


def test_a_directory_that_is_not_there_has_no_pages(tmp_path: Path) -> None:
    assert page_files(tmp_path / "absent") == ()


def test_a_page_directory_reached_through_a_link_keeps_its_pages(tmp_path: Path) -> None:
    (tmp_path / "real").mkdir()
    (tmp_path / "real/a.md").write_text("a", encoding="utf-8")
    (tmp_path / "linked").symlink_to(tmp_path / "real")
    assert page_files(tmp_path / "linked") == (tmp_path / "linked/a.md",)


def test_a_byte_order_mark_is_dropped(tmp_path: Path) -> None:
    page = tmp_path / "a.md"
    page.write_text("---\ntitle: A\n---\n", encoding="utf-8-sig")
    assert read_page_text(page) == "---\ntitle: A\n---\n"


def test_a_page_that_is_not_utf8_or_not_there_reads_as_none(tmp_path: Path) -> None:
    page = tmp_path / "a.md"
    page.write_bytes("caf\u00e9".encode("latin-1"))
    assert read_page_text(page) is None
    assert read_page_text(tmp_path / "absent.md") is None


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("---\ntitle: A\n---\nbody\n", ("title: A", "body\n")),
        ("---\r\ntitle: A\r\n---\r\nbody", ("title: A", "body")),
        ("---\ntitle: A\n---", ("title: A", "")),
        ("---\n---\nbody", ("", "body")),
        ("---\ntitle: A\n", ("", "---\ntitle: A\n")),
        ("intro\n---\nrest\n", ("", "intro\n---\nrest\n")),
        ("----\ntitle: A\n---\n", ("", "----\ntitle: A\n---\n")),
        ("---\na: 1\n---\none\n---\ntwo", ("a: 1", "one\n---\ntwo")),
    ],
)
def test_split_frontmatter(text: str, expected: tuple[str, str]) -> None:
    assert split_frontmatter(text) == expected


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("'It''s here'", "It's here"),
        ('"quoted"', "quoted"),
        ("bare", "bare"),
        ("'Alpha' and 'beta", "'Alpha' and 'beta"),
        ('the "last word"', 'the "last word"'),
        ("'", "'"),
        ("", ""),
    ],
)
def test_unquoted(value: str, expected: str) -> None:
    assert unquoted(value) == expected
