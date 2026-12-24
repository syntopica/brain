"""List the pages of one configured directory."""

from pathlib import Path

from tools.index.utf8_name import utf8_name


def page_files(directory: Path) -> tuple[Path, ...]:
    """The `*.md` files of a page directory, sorted, that belong to it.

    A directory named `x.md` and a dangling link are not pages, and following a
    link that leaves the directory would publish a file the configuration never
    named. A name that is not UTF-8 can be neither linked nor printed. Skipping
    them here keeps one odd entry from stopping every command; lint reports the
    last kind through `misnamed_pages`.
    """
    home = directory.resolve()
    return tuple(
        path
        for path in sorted(directory.glob("*.md"))
        if utf8_name(path.name) and path.is_file() and path.resolve().is_relative_to(home)
    )
