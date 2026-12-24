"""Remove the YAML comment that follows one scalar."""

import re

_QUOTED = re.compile(r"""'(?:[^']|'')*'|"(?:[^"\\]|\\.)*\"""")
# One space, not a run: a run would be rescanned from each of its characters.
_COMMENT = re.compile(r"(?:^|\s)#(?:\s.*)?$")


def without_comment(value: str) -> str:
    """The scalar without its trailing comment, as the SCHEMA template writes one.

    YAML starts a comment at any `#` after a space. Here a space must follow it
    as well: `summary: Fix for #12` loses half its text under the YAML rule, and
    no page author means that. Inside quotes nothing is a comment, and a quote
    that does not close is left alone.
    """
    if value[:1] in {"'", '"'}:
        quoted = _QUOTED.match(value)
        if quoted and _COMMENT.fullmatch(" " + value[quoted.end() :].lstrip()):
            return quoted.group()
        return value
    return _COMMENT.sub("", value, count=1).rstrip()
