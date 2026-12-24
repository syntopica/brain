"""The targets of the wikilinks a page body carries."""

import re

# A backtick fence cannot hold a backtick in its info string: "```x```" on one
# line is a code span, not an opening that hides the rest of the page.
_FENCE = re.compile(r"\s*(`{3,}(?=[^`]*$)|~{3,})")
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
        found = _FENCE.match(line)
        if fence:
            marker = line.strip()
            if found and marker.startswith(fence) and not marker.strip(fence[0]):
                fence = ""
            continue
        if found:
            fence = found.group(1)
            continue
        targets += [target.strip() for target in _LINK.findall(_CODE_SPAN.sub("", line))]
    return targets
