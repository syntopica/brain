"""Follow Markdown code fences from one line to the next."""

import re

from tools.index.code_fence import CodeFence

# The marks a line may carry before a fence: indentation, quotes, list items.
_LEAD = r"((?:\s|>|[-*+](?=\s)|\d{1,9}[.)](?=\s))*)"
# A backtick fence cannot hold a backtick in its info string: "```x```" on one
# line is a code span, not an opening that hides the rest of the page.
_FENCE = re.compile(_LEAD + r"(`{3,}(?=[^`]*$)|~{3,})")


def next_fence(line: str, fence: CodeFence | None) -> tuple[CodeFence | None, bool]:
    """The fence open after ``line``, and whether the line belongs to a code block.

    A fence closes on a run of its own character at least as long, alone on its
    line, or where the quote or list item holding it ends. An opening missed
    after a list marker costs the rest of the page, because the closing line
    then reads as an opening.
    """
    if fence is None or fence.left_by(line):
        found = _FENCE.match(line)
        if found is None:
            return None, False
        lead, run = found.groups()
        indent = len(lead.expandtabs(4)) if lead.strip() else 0
        return CodeFence(run, ">" in lead, indent), True
    marker = line.strip().lstrip("> \t") if fence.quoted else line.strip()
    closes = marker.startswith(fence.run) and not marker.strip(fence.run[0])
    return None if closes else fence, True
