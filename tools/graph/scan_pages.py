"""Scan pages: extracted from build.py."""

import os
from pathlib import Path

from tools.graph.directory_type import directory_type
from tools.graph.frontmatter_sources import frontmatter_sources
from tools.graph.page import Page
from tools.graph.pages_by_basename import pages_by_basename
from tools.graph.parse_frontmatter import parse_frontmatter
from tools.graph.resolved_targets import resolved_targets
from tools.index.link_targets import link_targets
from tools.index.page_files import page_files
from tools.index.read_page_text import read_page_text
from tools.index.split_frontmatter import split_frontmatter


def scan_pages(
    root: Path, directories: tuple[Path, ...], index: Path | None = None
) -> dict[str, Page]:
    """Every page under the configured page directories, keyed by `<dir>/<stem>`.

    ``index`` is left out where a page directory holds it: it links everything,
    so including it would flatten the orphan signal lint relies on. A page that
    cannot be read is absent too, and lint reports it.
    """
    pages: dict[str, Page] = {}
    for directory in directories:
        d = Path(os.path.relpath(directory, root)).as_posix()
        for f in page_files(directory, index):
            pid = f"{d}/{f.stem}"
            text = read_page_text(f)
            if text is None:
                continue
            fm = parse_frontmatter(text)
            pages[pid] = {
                "id": pid,
                "dir": d,
                "title": fm.get("title", f.stem),
                "type": fm.get("type", directory_type(d)),
                "updated": fm.get("updated", ""),
                "sources": set(frontmatter_sources(text)),
                "targets": link_targets(split_frontmatter(text)[1]),
            }
    # Resolution needs every page, so it happens once the scan is complete.
    by_basename = pages_by_basename(pages)
    for page in pages.values():
        page["targets"] = resolved_targets(page["targets"], by_basename, root)
    return pages
