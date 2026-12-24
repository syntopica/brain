"""The pages that could be related to one page at all."""

from collections.abc import Mapping

from tools.graph.page import Page


def candidate_partners(
    page: Page, by_source: Mapping[str, set[str]], neighbours: Mapping[str, set[str]]
) -> set[str]:
    """Every page sharing a source or a neighbour with `page`, linked ones left out.

    Type affinity alone never passes the threshold, so no other page can. Scoring
    every pair instead took 2.1 s for 2,000 pages, and four times that for twice
    as many (measured 2026-12-24).
    """
    linked = neighbours[page["id"]]
    partners: set[str] = set()
    for source in page["sources"]:
        partners |= by_source[source]
    for neighbour in linked:
        partners |= neighbours[neighbour]
    return partners - linked
