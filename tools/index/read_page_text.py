"""Read one page, or say that it cannot be read."""

from pathlib import Path


def read_page_text(path: Path) -> str | None:
    """The page's text without a byte-order mark, or None when it is not UTF-8.

    One page saved in another encoding used to stop index, lint and graph with
    a traceback. A caller that builds output skips the page, and lint names it.
    The mark is dropped here because `---` after it is not at the start of the
    text, which made lint report a closed frontmatter block as unclosed.
    """
    try:
        return path.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeDecodeError):
        return None
