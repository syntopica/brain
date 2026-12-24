"""Separate a page's frontmatter block from its body."""

import re

_FRONTMATTER = re.compile(r"---[ \t]*\r?\n(?:(.*?)\r?\n)?---[ \t]*(?:\r?\n|\Z)", re.DOTALL)


def split_frontmatter(text: str) -> tuple[str, str]:
    """The block between the fences and the body after them.

    Only a first line of `---` opens a block, and only when a later line closes
    it; otherwise the block is empty and the body is the whole text. A `---`
    rule in a page without frontmatter is part of what the page says.
    """
    found = _FRONTMATTER.match(text)
    if found is None:
        return "", text
    return found.group(1) or "", text[found.end() :]
