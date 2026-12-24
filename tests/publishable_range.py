"""Decide which commits the message scans read."""

import os
import subprocess
from pathlib import Path


def publishable_range(root: Path) -> str | None:
    """Return the range about to be published, or None where nothing defines one.

    CI names the range it was triggered for. A checkout falls back to what
    `origin/main` does not have; one without that ref has nothing to compare.
    """
    configured = os.environ.get("SYNTOPICA_COMMIT_RANGE")
    if configured:
        return configured
    known = subprocess.run(
        ["git", "rev-parse", "--verify", "--quiet", "origin/main"],
        cwd=root,
        capture_output=True,
        check=False,
    )
    return "origin/main..HEAD" if known.returncode == 0 else None
