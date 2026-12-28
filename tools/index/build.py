#!/usr/bin/env python3
"""Regenerate the configured index from page summaries, or check for drift."""

import argparse
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from tools.index.counted import counted
from tools.index.data_directory_not_found_error import DataDirectoryNotFoundError
from tools.index.exit_on_closed_pipe import exit_on_closed_pipe
from tools.index.find_data_directory import find_data_directory
from tools.index.invalid_syntopica_config_error import InvalidSyntopicaConfigError
from tools.index.load_syntopica_config import load_syntopica_config
from tools.index.missing_page_directories import missing_page_directories
from tools.index.normalized import normalized
from tools.index.ordered_page_directories import ordered_page_directories
from tools.index.read_page_text import read_page_text
from tools.index.rendered import rendered
from tools.index.split_frontmatter import split_frontmatter


def main(argv: list[str] | None = None) -> int:
    """Write the selected index, or return one if --check finds a stale map."""
    parser = argparse.ArgumentParser(prog="brain index", description=__doc__)
    parser.add_argument("--data", metavar="PATH")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args(argv)
    try:
        root = find_data_directory(args.data, os.environ, Path.cwd())
        config = load_syntopica_config(root, os.environ)
    except (DataDirectoryNotFoundError, InvalidSyntopicaConfigError) as error:
        print(str(error), file=sys.stderr)
        return 1
    directories = ordered_page_directories(config.pages)
    missing = missing_page_directories(config.index.parent, directories)
    if missing:
        # Rendering without them would drop their pages from the committed map.
        names = ", ".join(missing)
        print(f"page directory does not exist: {names}; index not written", file=sys.stderr)
        return 1
    if config.index.is_dir():
        print("the configured index is a directory, not a file", file=sys.stderr)
        return 1
    existing = read_page_text(config.index)
    if existing is not None and split_frontmatter(existing)[1] != existing:
        # The map is generated without frontmatter, so this is somebody's page.
        print("the configured index is a page with frontmatter; not overwritten", file=sys.stderr)
        return 1
    text = rendered(config.index.parent, directories, config.inbox, config.index)
    if args.check:
        if existing is not None and normalized(existing) == normalized(text):
            return 0
        print("index.md is out of date; run brain index", file=sys.stderr)
        return 1
    config.index.parent.mkdir(parents=True, exist_ok=True)
    # Encoded before the file is opened, so text that cannot be encoded leaves
    # the committed index as it was instead of empty.
    config.index.write_bytes(text.encode("utf-8"))
    # Counted in the text, so a page left out as unreadable is not claimed.
    listed = text.count("\n- [[")
    print(f"index.md: {counted(listed, 'page')}")
    return 0


if __name__ == "__main__":
    exit_on_closed_pipe()
    sys.exit(main())
