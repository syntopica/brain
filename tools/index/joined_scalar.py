"""Join the lines of one YAML scalar into the single line it means here."""

import re

from tools.index.without_comment import without_comment

_BLOCK_INDICATOR = re.compile(r"[>|][+-]?")


def joined_scalar(lines: list[str]) -> str:
    """The value those lines hold, without comments, its quotes still on.

    A block scalar (`>`, `|`, with an optional `+` or `-`) is a header, not
    content: the lines below it are the value, and a `#` in them is text.
    """
    remaining = iter(lines)
    for line in remaining:
        first = without_comment(line.strip())
        if first:
            break
    else:
        return ""

    if _BLOCK_INDICATOR.fullmatch(first):
        content = [line for line in remaining if line.strip()]
        if not content:
            return ""
        # A less-indented comment is outside the block.
        indent = content[0][: len(content[0]) - len(content[0].lstrip())]
        return " ".join(line.strip() for line in content if line.startswith(indent))
    rest = [line.strip() for line in remaining if line.strip()]
    return without_comment(" ".join([first, *rest]))
