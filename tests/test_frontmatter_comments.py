"""A page written from the template in SCHEMA.md reads as its values alone."""

import pytest

from tools.graph.parse_frontmatter import parse_frontmatter
from tools.index.folded_value import folded_value
from tools.index.without_comment import without_comment


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("2026-01-01 # an absolute date", "2026-01-01"),
        ("'one line' # as the index lists it", "'one line'"),
        ("'a # b, it''s' # note", "'a # b, it''s'"),
        ('"a \\" # b" # note', '"a \\" # b"'),
        ("'a # b'", "'a # b'"),
        ("# only a note", ""),
        ("value #", "value"),
        ("fix for #12", "fix for #12"),
        ("fix for #12 # note", "fix for #12"),
        ("C# and F# notes", "C# and F# notes"),
        ("https://one/#a", "https://one/#a"),
        ("'never closed # text", "'never closed # text"),
        ("'closed' then text # kept", "'closed' then text # kept"),
    ],
)
def test_without_comment(value: str, expected: str) -> None:
    assert without_comment(value) == expected


def test_a_quote_open_across_lines_hides_no_comment_marker() -> None:
    assert folded_value("summary: 'one # two\n  three' # note", "summary") == "'one # two three'"


def test_a_block_scalar_keeps_its_hashes_and_loses_its_header_note() -> None:
    assert (
        folded_value("summary: >- # note\n  one # two\n\n  three", "summary") == "one # two three"
    )


def test_the_template_fields_carry_no_comment() -> None:
    text = "---\ntitle: # todo\n  A\ntype: note # one of ours\nupdated: 2026-01-01 # a date\n---\n"
    assert parse_frontmatter(text) == {"title": "A", "type": "note", "updated": "2026-01-01"}
