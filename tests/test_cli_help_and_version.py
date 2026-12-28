"""`brain --version` and `brain <command> --help` answer without an instance."""

from pathlib import Path

import pytest

from tools.index.brain_cli import brain_cli


def test_version(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as stopped:
        brain_cli(["--version"])
    assert stopped.value.code == 0
    assert capsys.readouterr().out.startswith("brain ")


@pytest.mark.parametrize("command", ["index", "graph", "lint", "doctor", "find", "page"])
def test_command_help(
    command: str,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capfd: pytest.CaptureFixture[str],
) -> None:
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("SYNTOPICA_DATA", raising=False)
    try:
        code = brain_cli([command, "--help"])
    except SystemExit as stopped:
        code = stopped.code
    assert code == 0
    assert f"usage: brain {command}" in capfd.readouterr().out
