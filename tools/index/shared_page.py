"""Whether a page belongs to a brain other instances also mount."""

from pathlib import Path

from tools.graph.page import Page


def shared_page(root: Path, page: Page, shared: tuple[Path, ...]) -> bool:
    """True when the page's directory lies under one of the declared shared roots."""
    directory = (root / page["dir"]).resolve()
    return any(directory.is_relative_to(base) for base in shared)
