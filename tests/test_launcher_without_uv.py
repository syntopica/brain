"""The launcher says what to install when it finds neither .venv nor uv."""

import shutil
import subprocess
import sys
from pathlib import Path

from tests.tool_paths import ROOT


def test_a_missing_uv_is_one_line_and_not_a_traceback(tmp_path: Path) -> None:
    launcher = tmp_path / "bin/brain"
    launcher.parent.mkdir()
    shutil.copy(ROOT / "bin/brain", launcher)
    result = subprocess.run(
        [sys.executable, str(launcher), "doctor"],
        env={"PATH": str(tmp_path / "empty")},
        capture_output=True,
        text=True,
        check=False,
        timeout=30,
    )
    assert result.returncode == 1
    assert "install uv" in result.stderr and "Traceback" not in result.stderr
    assert len(result.stderr.splitlines()) == 1
