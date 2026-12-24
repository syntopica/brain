"""Read the commits a push would publish."""

import subprocess
from pathlib import Path
from typing import NamedTuple


class UnpublishedCommit(NamedTuple):
    """One commit as the public will read it."""

    sha: str
    identities: frozenset[str]
    message: str


def unpublished_commits(root: Path, commit_range: str) -> list[UnpublishedCommit]:
    """Return the commits in `commit_range`, raising when Git cannot resolve it."""
    logged = subprocess.run(
        ["git", "log", "-z", "--format=%h%x1f%an <%ae>%x1f%cn <%ce>%x1f%B", commit_range],
        cwd=root,
        capture_output=True,
        text=True,
        check=True,
    )
    records = [record.split("\x1f", 3) for record in logged.stdout.split("\0") if record]
    return [
        UnpublishedCommit(sha, frozenset({author, committer}), message)
        for sha, author, committer, message in records
    ]
