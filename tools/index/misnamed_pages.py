"""List the page files whose names no command can print."""

from pathlib import Path

from tools.index.utf8_name import utf8_name


def misnamed_pages(directory: Path) -> tuple[str, ...]:
    """The names `page_files` leaves out for not being UTF-8, bytes escaped."""
    return tuple(
        path.stem.encode("utf-8", "backslashreplace").decode("utf-8")
        for path in sorted(directory.glob("*.md"))
        if not utf8_name(path.name)
    )
