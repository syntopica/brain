"""The `sources:` entries a page's frontmatter lists, in order."""

import re

from tools.index.joined_scalar import joined_scalar
from tools.index.split_frontmatter import split_frontmatter
from tools.index.unquoted import unquoted
from tools.index.without_comment import without_comment

ITEM = re.compile(r"\s*-(?:\s+(.*))?")


def frontmatter_sources(text: str) -> list[str]:
    """Every entry under the `sources:` key, or an empty list when there is none.

    In page order and with repeats, because a claim marker is a position:
    `[S2]` is the second entry, whatever sorts before it.

    A block list only, which is the shape SCHEMA.md defines; a page whose
    frontmatter is missing or unterminated carries no sources, and that is the
    honest answer rather than a parse error - the graph is a view, and one
    malformed page must not stop it being drawn. An entry may start at column
    zero, and one Prettier wrapped continues on the indented lines below it:
    stopping there lost that entry's tail and every entry after it.
    """
    entries: list[list[str]] = []
    collecting = False
    item_indent: int | None = None
    for line in split_frontmatter(text)[0].split("\n"):
        if not collecting:
            collecting = without_comment(line).rstrip() == "sources:"
            continue
        indent = len(line) - len(line.lstrip())
        # Hash lines deeper than the item may be quoted or block content.
        if (item_indent is None or indent <= item_indent) and not without_comment(line).strip():
            continue
        item = ITEM.fullmatch(line.rstrip())
        # Only sibling dashes start entries. A deeper dash can be scalar text.
        if item and (item_indent is None or indent == item_indent):
            item_indent = indent
            entries.append([item.group(1) or ""])
        elif item_indent is not None and indent > item_indent:
            entries[-1].append(line)
        else:
            break
    return [value for entry in entries if (value := unquoted(joined_scalar(entry)))]
