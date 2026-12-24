"""Bounded, local Git inspection independent of ambient repository settings."""

from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path

from tools.index.git_inspection_timeout_error import GitInspectionTimeoutError
from tools.index.invalid_syntopica_config_error import InvalidSyntopicaConfigError


def run_syntopica_git(root: Path, arguments: tuple[str, ...]) -> subprocess.CompletedProcess[str]:
    """Inspect a selected checkout without global configuration or inherited GIT_DIR."""
    # The caller's git, which `doctor` also reports on; the system directories
    # only when a narrow environment names none.
    git = shutil.which("git") or shutil.which("git", path=os.defpath)
    if git is None:
        raise InvalidSyntopicaConfigError("Cannot find git on PATH")
    # Without a home directory Git refuses the whole repository when its own
    # configuration holds a path such as `core.hooksPath` starting with a tilde.
    # The global configuration in that directory stays unread.
    home = {"HOME": os.environ["HOME"]} if os.environ.get("HOME") else {}
    try:
        return subprocess.run(
            [git, "-c", "core.fsmonitor=false", "-C", str(root), *arguments],
            capture_output=True,
            text=True,
            check=False,
            timeout=5,
            env={
                **home,
                "PATH": os.defpath,
                "GIT_CONFIG_NOSYSTEM": "1",
                "GIT_CONFIG_GLOBAL": os.devnull,
            },
        )
    except subprocess.TimeoutExpired:
        raise GitInspectionTimeoutError("Git inspection timed out") from None
    except (OSError, UnicodeError):
        raise InvalidSyntopicaConfigError("Cannot inspect configured Git repository") from None
