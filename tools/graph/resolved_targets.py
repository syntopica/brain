"""Turn link targets as written into the page ids they mean."""

import os
from collections.abc import Iterable, Mapping
from pathlib import Path

from tools.graph.resolve_bare_target import resolve_bare_target


def resolved_targets(
    targets: Iterable[str], by_basename: Mapping[str, tuple[str, ...]], root: Path
) -> list[str]:
    """The targets with bare names resolved, and what names no page left out."""
    resolved = []
    for target in targets:
        if "/" in target:
            resolved.append(target)
            continue
        bare = resolve_bare_target(target, by_basename)
        if bare is None:
            continue
        # `[[index]]` names a file beside the index, which is not a page. os.path
        # because `Path.is_file` raises on a name too long to exist.
        if target not in by_basename and os.path.isfile(root / f"{target}.md"):
            continue
        resolved.append(bare)
    return resolved
