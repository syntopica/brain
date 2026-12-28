"""Dispatch the public brain commands from the caller's working directory."""

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from tools.graph.build import main as graph_main
from tools.index.brain_lint import brain_lint
from tools.index.brain_page import brain_page
from tools.index.brain_version import brain_version
from tools.index.command_help import COMMAND_HELP
from tools.index.data_directory_not_found_error import DataDirectoryNotFoundError
from tools.index.doctor_document import doctor_document
from tools.index.doctor_report import doctor_report
from tools.index.doctor_skip_arguments import doctor_skip_arguments
from tools.index.exit_on_closed_pipe import exit_on_closed_pipe
from tools.index.find_data_directory import find_data_directory
from tools.index.invalid_syntopica_config_error import InvalidSyntopicaConfigError
from tools.index.lint_document import lint_document
from tools.index.load_syntopica_config import load_syntopica_config


def brain_cli(argv: list[str] | None = None) -> int:
    """Resolve instance selection once, preserving subcommand arguments."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", action="version", version=f"brain {brain_version()}")
    parser.add_argument("--data", metavar="PATH")
    parser.add_argument("command", choices=("index", "graph", "lint", "doctor", "find", "page"))
    parser.add_argument("arguments", nargs=argparse.REMAINDER)
    args = parser.parse_args(argv)
    options = (
        args.arguments[: args.arguments.index("--")] if "--" in args.arguments else args.arguments
    )
    if {"-h", "--help"} & set(options):
        # Answered before the instance is resolved: help needs no wiki.
        if args.command in COMMAND_HELP:
            print(COMMAND_HELP[args.command])
            return 0
        if args.command == "graph":
            return graph_main(["--help"])
        script = Path(__file__).resolve().parents[1] / args.command / "build.py"
        return subprocess.run([sys.executable, str(script), "--help"], check=False).returncode
    try:
        root = find_data_directory(args.data, os.environ, Path.cwd())
        if args.command == "lint" and args.arguments not in ([], ["--json"]):
            parser.error("lint accepts only --json")
        as_json = args.arguments[:1] == ["--json"]
        if args.command == "doctor" and as_json:
            try:
                skip = doctor_skip_arguments(args.arguments)
            except ValueError as error:
                parser.error(str(error))
            print(json.dumps(doctor_document(root, os.environ, skip)))
            return 0
        if args.command == "doctor" and args.arguments:
            parser.error("doctor accepts only --json [--skip NAME]...")
        if args.command == "doctor":
            return doctor_report(root, os.environ)
        if args.command in ("index", "graph", "find"):
            # These load and validate the configuration themselves. Loading it
            # here as well ran the git root and remote checks twice, about 20
            # git processes each: that and a second interpreter put `brain graph
            # --json --no-html` at p95 2.15 s against `graph.py` alone at 0.73 s
            # and a 2 s polling budget (measured 2026-10-03). Graph runs
            # in-process because it is the command polled.
            if args.command == "graph":
                return graph_main(["--data", str(root), *args.arguments])
            script = Path(__file__).resolve().parents[1] / args.command / "build.py"
            return subprocess.run(
                [sys.executable, str(script), "--data", str(root), *args.arguments], check=False
            ).returncode
        config = load_syntopica_config(root, os.environ)
        if args.command == "lint" and as_json:
            print(json.dumps(lint_document(config), ensure_ascii=False))
            return 0
        if args.command == "lint":
            return brain_lint(config)
        return brain_page(config, args.arguments)
    except (DataDirectoryNotFoundError, InvalidSyntopicaConfigError) as error:
        print(str(error), file=sys.stderr)
        return 1


if __name__ == "__main__":
    exit_on_closed_pipe()
    raise SystemExit(brain_cli())
