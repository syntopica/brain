"""The state of an open Markdown code fence."""

import re
from typing import NamedTuple


class CodeFence(NamedTuple):
    """The opening run and required list indentation at each quote depth."""

    run: str
    indents: tuple[int, ...]

    @classmethod
    def opened(cls, lead: str, run: str) -> "CodeFence":
        """Count item widths separately on either side of each quote marker."""
        parts = re.split(r"> ?", lead.expandtabs(4))
        return cls(run, tuple(len(part) if part.strip() else 0 for part in parts))

    def content(self, line: str) -> str | None:
        """Remove only the enclosing quotes, returning None outside the block."""
        text = line.expandtabs(4)
        for indent in self.indents[:-1]:
            marker = text.lstrip()
            if len(text) - len(marker) < indent or not marker.startswith(">"):
                return None
            text = marker[1:].removeprefix(" ")
        if text.strip() and len(text) - len(text.lstrip()) < self.indents[-1]:
            return None
        return text.strip()
