"""Every wiki page as the two things retrieval scores: its text and its links."""

import os
import unicodedata
from pathlib import Path
from typing import TYPE_CHECKING

from tools.graph.scan_pages import scan_pages
from tools.index.folded_value import folded_value
from tools.index.page_files import page_files
from tools.index.read_page_text import read_page_text
from tools.index.split_frontmatter import split_frontmatter
from tools.index.unquoted import unquoted

if TYPE_CHECKING:
    from tools.eval.page import Page

PAGE_DIRS = ["projects", "business", "people", "topics", "personal"]


def load_pages(
    root: Path, directories: tuple[Path, ...] | None = None, index: Path | None = None
) -> dict[str, "Page"]:
    """Read every scored page under `root`, keyed by page id.

    ``directories`` are resolved paths, defaulting to this wiki's established
    sections under ``root`` so the eval baseline keeps reading exactly what it
    always read. `brain find` passes the configured ones, and they are paths
    rather than names because a name is not a location: a configured
    `curated/captures` reduced to `captures` resolves to whatever `captures`
    sits under the root, which in a real instance is the capture archive -- the
    one directory this command exists to stay out of (reproduced by review,
    2026-09-16).

    Keyed by page id (`topics/llm-wiki`), the same id `queries.toml` names
    and `tools/graph/build.py` uses, so a ground-truth entry and a graph finding
    are talking about the same thing.

    ``index``, the generated map, is deliberately absent, for the graph's reason one step further
    on: it lists every page by construction, so a retrieval baseline that could
    return it would score a hit on every question ever asked. The reader starts
    there; the measurement is about where they go next.

    Title and summary are kept apart from the body because they are what a
    reader sees first under SCHEMA's query discipline - frontmatter and the
    summary paragraph before anything else - and a baseline that ignored that
    ordering would not be scoring the discipline the wiki actually states.

    Links are the graph's own edges rather than a second reading of the body:
    the two readings disagreed about bare names, so a link lint counted was
    missing from the PageRank walk.
    """
    if directories is None:
        directories = tuple(root / name for name in PAGE_DIRS)
    scanned = scan_pages(root, directories, index)
    pages: dict[str, Page] = {}
    for directory in directories:
        section = Path(os.path.relpath(directory, root)).as_posix()
        for path in page_files(directory, index):
            page_id = f"{section}/{path.stem}"
            text = read_page_text(path)
            if text is None or page_id not in scanned:
                continue
            # Text pasted from a PDF or a file name can hold decomposed accents,
            # which look the same and match nothing `query_terms` returns.
            text = unicodedata.normalize("NFC", text)
            front, body = split_frontmatter(text)
            pages[page_id] = {
                "id": page_id,
                "path": path,
                "text": text,
                "title": unquoted(folded_value(front, "title"))
                or unicodedata.normalize("NFC", path.stem),
                "summary": unquoted(folded_value(front, "summary")),
                "body": body,
                "links": {t for t in scanned[page_id]["targets"] if t in scanned},
            }
    return pages
