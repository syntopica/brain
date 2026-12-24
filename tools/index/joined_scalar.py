"""Join the lines of one YAML scalar into the single line it means here."""

import re

from tools.index.without_comment import without_comment

_BLOCK_INDICATOR = re.compile(r"[>|][+-]?")


def joined_scalar(lines: list[str]) -> str:
    """The value those lines hold, without comments, its quotes still on.

    A block scalar (`>`, `|`, with an optional `+` or `-`) is a header, not
    content: the lines below it are the value, and a `#` in them is text.
    """
    first, *rest = [line.strip() for line in lines]
    first = without_comment(first)
    if _BLOCK_INDICATOR.fullmatch(first):
        return " ".join(part for part in rest if part)
    return without_comment(" ".join(part for part in (first, *rest) if part))
