"""Follow a Markdown code fence from one line to the next."""

import re

# A backtick fence cannot hold a backtick in its info string: "```x```" on one
# line is a code span, not an opening that hides the rest of the page.
_FENCE = re.compile(r"\s*(`{3,}(?=[^`]*$)|~{3,})")


def next_fence(line: str, fence: str) -> str:
    """The fence open after ``line``, given the one open before it, or "".

    A fence closes on a run of its own character at least as long, alone on its
    line. A line belongs to a code block when a fence is open on either side.
    """
    found = _FENCE.match(line)
    if not fence:
        return found.group(1) if found else ""
    marker = line.strip()
    closes = found and marker.startswith(fence) and not marker.strip(fence[0])
    return "" if closes else fence
