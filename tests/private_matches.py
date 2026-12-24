"""Run the private patterns over a text."""

import subprocess
from pathlib import Path

# The backlog tool's own public file name, which its rule block in CLAUDE.md
# spells. A pattern list may carry it to keep a private index out of a tree;
# the name alone is not instance data.
_PUBLIC_TERMS = frozenset({"todo_history_index"})


def private_matches(patterns: Path, text: str) -> list[str]:
    """Return what the patterns match, less the terms that are public anyway."""
    result = subprocess.run(
        ["rg", "-a", "-o", "-i", "-f", str(patterns), "-"],
        input=text,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )
    if result.returncode not in (0, 1):
        raise RuntimeError(result.stderr)
    return [match for match in result.stdout.splitlines() if match.lower() not in _PUBLIC_TERMS]
