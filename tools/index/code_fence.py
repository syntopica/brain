"""The state of an open Markdown code fence."""

from typing import NamedTuple


class CodeFence(NamedTuple):
    """The run that opened it, and the quote or list item it lives in.

    `indent` is the column its list item's text starts at, 0 outside a list.
    """

    run: str
    quoted: bool
    indent: int

    def left_by(self, line: str) -> bool:
        """Whether ``line`` is outside the quote or item, which ends the fence."""
        if self.quoted:
            return not line.lstrip().startswith(">")
        text = line.expandtabs(4)
        return bool(text.strip()) and len(text) - len(text.lstrip()) < self.indent
