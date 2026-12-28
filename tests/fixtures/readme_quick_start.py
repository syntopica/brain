"""The shell blocks of the README's quick start, in reading order."""

import re
from pathlib import Path


def readme_quick_start(readme: Path) -> list[tuple[str, str]]:
    """Each `(language, body)` of the `bash` and `console` blocks."""
    text = readme.read_text(encoding="utf-8")
    # The next heading is named: the example pages hold `##` lines of their own.
    section = text.split("\n## Quick start\n", 1)[1].split("\n## What you get\n", 1)[0]
    return re.findall(r"^```(bash|console)\n(.*?)^```$", section, re.MULTILINE | re.DOTALL)
