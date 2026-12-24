"""`brain graph | head -1` prints one line and no traceback."""

import os
import signal
import subprocess
import sys
from pathlib import Path

import pytest

from tests.fixtures.make_data_directory import make_data_directory
from tests.tool_paths import TOOLS_ROOT


@pytest.mark.skipif(not hasattr(signal, "SIGPIPE"), reason="no SIGPIPE here")
@pytest.mark.parametrize("arguments", [["graph", "--no-html"], ["lint"], ["find", "body"]])
def test_a_reader_that_left_is_not_an_error(tmp_path: Path, arguments: list[str]) -> None:
    root = make_data_directory(tmp_path, {f"notes/P{i}.md": "[[gone]] body\n" for i in range(3)})
    reader, writer = os.pipe()
    os.close(reader)
    try:
        result = subprocess.run(
            [sys.executable, TOOLS_ROOT / "index/brain_cli.py", "--data", root, *arguments],
            stdout=writer,
            stderr=subprocess.PIPE,
            text=True,
            check=False,
        )
    finally:
        os.close(writer)
    assert "Traceback" not in result.stderr
    assert "BrokenPipe" not in result.stderr
