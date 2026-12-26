"""Frontmatter source extraction used by graph scanning."""

import pytest

from tools.graph.frontmatter_sources import frontmatter_sources


def test_sources_are_read_from_the_block_list() -> None:
    text = "---\ntitle: A\nsources:\n  - https://one\n  - https://two\n---\nbody\n"
    assert frontmatter_sources(text) == ["https://one", "https://two"]


def test_source_entries_are_unquoted() -> None:
    text = "---\nsources:\n  - 'https://one'\n  - \"https://two\"\n---\n"
    assert frontmatter_sources(text) == ["https://one", "https://two"]


def test_the_block_stops_at_the_next_key() -> None:
    """A later key ends the list; its value must not be read as a source."""
    text = "---\nsources:\n  - https://one\nupdated: 2026-01-01\n  - https://two\n---\n"
    assert frontmatter_sources(text) == ["https://one"]


def test_a_page_with_no_frontmatter_has_no_sources() -> None:
    assert frontmatter_sources("# just a body\n") == []


def test_an_unterminated_frontmatter_yields_no_sources_rather_than_raising() -> None:
    """One malformed page must not stop the graph being drawn."""
    assert frontmatter_sources("---\nsources:\n  - https://one\n") == []


def test_entries_keep_the_order_and_repeats_that_claim_markers_count() -> None:
    text = "---\nsources:\n  - zeta\n  - alpha\n  - zeta\n---\n"
    assert frontmatter_sources(text) == ["zeta", "alpha", "zeta"]


@pytest.mark.parametrize(
    "block",
    [
        "sources: # provenance, append-only\n  - one two\n  - three",
        "sources:\n- one two\n- three",
        "sources:\n  - one\n    two\n  - three",
        "sources:\n  - 'one\n    two'\n  - three # why",
        "sources:\n  - >-\n    one\n    two\n  - three",
        "sources:\n  # a note\n  - one two\n\n  - three\ntitle: A",
        "sources:\r\n  - one two\r\n  - three\r\n",
    ],
    ids=["key comment", "column zero", "wrapped", "wrapped quoted", "block", "gaps", "crlf"],
)
def test_every_entry_is_read_whole(block: str) -> None:
    assert frontmatter_sources(f"---\n{block}\n---\n") == ["one two", "three"]


def test_a_url_fragment_is_not_a_comment() -> None:
    assert frontmatter_sources("---\nsources:\n  - https://one/#a\n---\n") == ["https://one/#a"]


@pytest.mark.parametrize("value", ["| # note\n    one\n\n    # two", "'one\n    # two\n    three'"])
def test_a_hash_line_inside_a_source_is_content(value: str) -> None:
    text = f"---\nsources:\n  - {value}\n  # between entries\n  - next\n---\n"
    expected = "one # two" if value.startswith("|") else "one # two three"
    assert frontmatter_sources(text) == [expected, "next"]


@pytest.mark.parametrize(
    "block",
    [
        "sources: # provenance, append-only\n- 'one\n  - two' # note\n- three\n- three",
        "sources:\n  - >-\n    one\n    - two\n  - three\n  - three",
    ],
)
def test_a_dash_inside_a_wrapped_source_does_not_shift_citations(block: str) -> None:
    text = f"---\n{block}\ncontradictions:\n- unrelated\n---\n- body\n"
    assert frontmatter_sources(text) == ["one - two", "three", "three"]


@pytest.mark.parametrize(
    "block",
    [
        "sources: [one, two] # inline",
        "sources: one # scalar",
        "sources: # empty\ncontradictions:\n- unrelated",
        "metadata:\n  sources: # nested\n  - unrelated",
        "# sources:\n- unrelated",
        "sources: # provenance\n-not-an-item",
    ],
)
def test_only_a_top_level_sources_block_list_counts(block: str) -> None:
    assert frontmatter_sources(f"---\n{block}\n---\nsources:\n- body\n") == []
