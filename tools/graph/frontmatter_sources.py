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
    for line in split_frontmatter(text)[0].split("\n"):
        if not collecting:
            collecting = without_comment(line).rstrip() == "sources:"
            continue
        if not without_comment(line).strip():
            continue
        item = ITEM.fullmatch(line.rstrip())
        if item:
            entries.append([item.group(1) or ""])
        elif entries and line[0].isspace():
            entries[-1].append(line)
        else:
            break
    return [value for entry in entries if (value := unquoted(joined_scalar(entry)))]
