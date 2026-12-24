"""List the files Git would publish from this checkout."""

import os.path
import subprocess
from pathlib import Path


def tracked_files(root: Path) -> list[str]:
    """Return the tracked names that still exist, in Git's order.

    Tracked files only: an ignored working copy - a rendered launchd job, a
    local override - is this machine's, never the engine's. A staged deletion
    leaves its name in the index while the file is already gone.
    """
    listed = subprocess.run(
        ["git", "ls-files", "-z"], cwd=root, capture_output=True, text=True, check=True
    )
    return [name for name in listed.stdout.split("\0") if name and os.path.lexists(root / name)]
