"""Locate the private patterns the audit scans read."""

import os
from pathlib import Path


def private_pattern_file() -> Path | None:
    """Return the configured pattern file, or None when none is configured.

    A file that cannot do its job is an error, not a skip: an empty one matches
    nothing and passes, and a blank line matches every file.
    """
    configured = os.environ.get("SYNTOPICA_PERSONAL_DATA_PATTERNS")
    if not configured:
        return None
    lines = Path(configured).read_text(encoding="utf-8").splitlines()
    if not lines:
        raise ValueError("SYNTOPICA_PERSONAL_DATA_PATTERNS names an empty file")
    if any(not line.strip() for line in lines):
        raise ValueError("SYNTOPICA_PERSONAL_DATA_PATTERNS names a file with a blank line")
    return Path(configured)
