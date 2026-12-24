"""Index page ids by their file name, the form a bare link is written in."""

from collections.abc import Iterable


def pages_by_basename(page_ids: Iterable[str]) -> dict[str, tuple[str, ...]]:
    """Every page id under the name it has without its directory."""
    by_basename: dict[str, tuple[str, ...]] = {}
    for page_id in page_ids:
        stem = page_id.rpartition("/")[2]
        by_basename[stem] = (*by_basename.get(stem, ()), page_id)
    return by_basename
