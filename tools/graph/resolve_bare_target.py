"""Resolve a link written without its directory, when that is unambiguous."""

import re
from collections.abc import Mapping

# Page filenames are kebab-case (SCHEMA.md, enforced by lint); citation markers
# such as `[[S1]]`, `[[S<n>]]` and `[[OWN]]` are not, and never name a page.
PAGE_NAME = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")


def resolve_bare_target(target: str, by_basename: Mapping[str, tuple[str, ...]]) -> str | None:
    """The page id a `[[name]]` link means, or None when nothing is meant.

    The documented form carries the directory, and the scanner used to drop
    every target without one - silently, so six links in a three-page wiki
    produced a graph with no edges and three orphans, and lint reported no
    issue. A name that matches exactly one page is not ambiguous, so it now
    resolves.

    A name matching several pages is ambiguous, and a page-shaped name matching
    none is missing: both return the name itself, which the caller reports as
    unresolved. Dropping the missing ones hid every link a shared brain makes to
    its author's private pages. Anything else is ignored, because citation
    markers like `[[S1]]` are written in this position in numbers - nearly 6,000 of
    them in one live wiki - and are not page links.
    """
    matches = by_basename.get(target, ())
    if len(matches) == 1:
        return matches[0]
    if matches or PAGE_NAME.fullmatch(target):
        return target
    return None
