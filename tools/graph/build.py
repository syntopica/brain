#!/usr/bin/env python3
"""Build an offline graph beside the configured index and report wiki quality."""

import argparse
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from tools.graph.build_nodes import build_nodes
from tools.graph.graph_document import graph_document
from tools.graph.link_components import link_components
from tools.graph.pages_by_basename import pages_by_basename
from tools.graph.print_related import print_related
from tools.graph.related_document import related_document
from tools.graph.resolved_targets import resolved_targets
from tools.graph.scan_pages import scan_pages
from tools.graph.undirected_neighbours import undirected_neighbours
from tools.index.data_directory_not_found_error import DataDirectoryNotFoundError
from tools.index.exit_on_closed_pipe import exit_on_closed_pipe
from tools.index.find_data_directory import find_data_directory
from tools.index.invalid_syntopica_config_error import InvalidSyntopicaConfigError
from tools.index.link_targets import link_targets
from tools.index.load_syntopica_config import load_syntopica_config
from tools.index.missing_page_directories import missing_page_directories
from tools.index.ordered_page_directories import ordered_page_directories
from tools.index.read_page_text import read_page_text


def main(argv: list[str] | None = None) -> int:
    """Rebuild graph.html and print every graph-quality issue the walk found."""
    parser = argparse.ArgumentParser(prog="brain graph", description=__doc__)
    parser.add_argument("--data", metavar="PATH")
    parser.add_argument("--json", action="store_true", help="print a document; never writes")
    parser.add_argument("--no-html", action="store_true", help="do not write graph.html")
    parser.add_argument("--related", action="store_true", help="with --json: unlinked pairs")
    parser.add_argument("--limit", type=int, default=10, metavar="N")
    args = parser.parse_args(argv)
    if args.related and not args.json:
        parser.error("--related requires --json")
    if args.limit < 1:
        parser.error("--limit must be a positive integer")
    try:
        root = find_data_directory(args.data, os.environ, Path.cwd())
        config = load_syntopica_config(root, os.environ)
    except (DataDirectoryNotFoundError, InvalidSyntopicaConfigError) as error:
        print(str(error), file=sys.stderr)
        return 1
    directories = ordered_page_directories(config.pages)
    for section in missing_page_directories(config.index.parent, directories):
        print(f"page directory does not exist: {section}", file=sys.stderr)
    if args.json:
        found = scan_pages(config.index.parent, directories, config.index)
        document = related_document(found, args.limit) if args.related else graph_document(found)
        print(json.dumps(document, ensure_ascii=False))
        return 0
    output = config.index.with_name("graph.html")
    unsafe = output.is_symlink() or output.is_dir() or output == config.index
    if not args.no_html and (unsafe or not output.resolve().is_relative_to(root)):
        print("Graph output must be a separate file inside the data directory", file=sys.stderr)
        return 1
    pages = scan_pages(config.index.parent, directories, config.index)

    edges: list[list[str]] = []
    dangling: list[tuple[str, str]] = []
    self_links: list[str] = []
    inbound: dict[str, list[str]] = {pid: [] for pid in pages}
    for p in pages.values():
        for t in dict.fromkeys(p["targets"]):  # dedup, keep order
            if t not in pages:
                dangling.append((p["id"], t))
            elif t == p["id"]:
                self_links.append(p["id"])
            else:
                edges.append([p["id"], t])
                inbound[t].append(p["id"])

    neighbours = undirected_neighbours(pages, edges)
    nodes = build_nodes(pages, inbound)

    orphans = sorted(n["id"] for n in nodes if n["in"] == 0)
    dangling_pairs = sorted(set(dangling))
    data = {
        "nodes": nodes,
        "edges": edges,
        "dangling": dangling_pairs,
        "orphans": orphans,
    }

    if not args.no_html:
        template = (Path(__file__).resolve().parent / "viewer.html").read_text(encoding="utf-8")
        # The data sits inside a <script> element, where a title carrying
        # `</script>` would end the block and turn the rest into markup.
        payload = json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_bytes(template.replace("/*__DATA__*/", payload).encode("utf-8"))
    # An index that is missing or unreadable lists nothing, and every page says so.
    listed = link_targets(read_page_text(config.index) or "")
    indexed = set(resolved_targets(listed, pages_by_basename(pages), config.index.parent))
    unindexed = sorted(set(pages) - indexed)
    print(
        f"pages {len(nodes)}  links {len(edges)}  orphans {len(orphans)}  "
        f"dangling {len(dangling_pairs)}  unindexed {len(unindexed)}"
    )
    if not args.no_html:
        print(f"wrote {output}")
    for source, target in dangling_pairs:
        print(f"  dangling: {source} -> [[{target}]]")
    for pid in unindexed:
        # Named with who does link there: the index is the one place a page is
        # reachable from without already knowing it exists, so a page missing
        # from it is found only by whoever already found it.
        linked_from = ", ".join(inbound[pid]) or "nothing"
        print(f"  not in index.md: {pid} (linked from {linked_from})")
    for target in sorted(indexed - set(pages)):
        print(f"  index.md links nowhere: [[{target}]]")
    for pid in sorted(set(self_links)):
        print(f"  self-link: {pid}")
    for pid in sorted(n["id"] for n in nodes if n["out"] == 0):
        print(f"  links to no other page: {pid}")
    components = link_components(neighbours)
    for members in components[1:]:
        print(f"  cluster reachable from nothing else: {', '.join(members)}")
    print_related(pages, neighbours)
    return 0


if __name__ == "__main__":
    exit_on_closed_pipe()
    sys.exit(main())
