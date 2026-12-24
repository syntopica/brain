"""Name the configured page directories that are not there."""

import os
from pathlib import Path


def missing_page_directories(root: Path, directories: tuple[Path, ...]) -> tuple[str, ...]:
    """The id of every page directory that does not exist, in the given order.

    Globbing one yields nothing, so without this a shared brain nobody mounted
    reads as a section with no pages, and every command calls that healthy.
    """
    return tuple(
        Path(os.path.relpath(directory, root)).as_posix()
        for directory in directories
        if not directory.is_dir()
    )
