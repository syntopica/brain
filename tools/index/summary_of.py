"""Summary of: extracted from build.py."""

from pathlib import Path

from tools.index.raw_summary import raw_summary
from tools.index.read_page_text import read_page_text
from tools.index.split_frontmatter import split_frontmatter
from tools.index.unquoted import unquoted


def summary_of(path: Path) -> str | None:
    """The page's `summary:` with its YAML quoting removed, or "" if it has none.

    A page with no frontmatter, or whose frontmatter is never closed, has no
    summary rather than being an error: the index still lists it, and the
    caller reports it on stderr. None means the page itself cannot be read.
    """
    text = read_page_text(path)
    if text is None:
        return None
    return unquoted(raw_summary(split_frontmatter(text)[0]))
