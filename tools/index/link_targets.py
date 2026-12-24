"""The targets of the wikilinks a page body carries."""

import re

from tools.index.next_fence import next_fence

# A span ends at a run of as many backticks as opened it, so one written with two
# can quote a single one. A run with no partner on its line opens nothing.
_CODE_SPAN = re.compile(r"(?<!`)(`+)(?!`).+?(?<!`)\1(?!`)")
# The target excludes `[`, so an unclosed `[[` cannot absorb the next link, and
# the backslash of `[[page\|alias]]`, the form a link takes inside a table.
_LINK = re.compile(r"\[\[([^\[\]|#\\\n]+)\\?(?:[|#][^\[\]\n]*)?\]\]")


def link_targets(body: str) -> list[str]:
    """Every link target in order, as written, leaving out quoted link syntax.

    Code is dropped line by line. One expression over the whole body paired a
    stray backtick with the next one, paragraphs away, and deleted every link
    in between.
    """
    targets: list[str] = []
    fence = ""
    for line in body.splitlines():
        before, fence = fence, next_fence(line, fence)
        if before or fence:
            continue
        targets += [target.strip() for target in _LINK.findall(_CODE_SPAN.sub("", line))]
    return targets
