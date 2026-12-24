"""The commit-msg hook refuses assistant credits and session links."""

import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
HOOK = ROOT / ".lefthook" / "commit-msg" / "reject-assistant-trailers.sh"


def _run(tmp_path: Path, message: str) -> subprocess.CompletedProcess[str]:
    path = tmp_path / "COMMIT_EDITMSG"
    path.write_text(message, encoding="utf-8")
    return subprocess.run(
        ["bash", str(HOOK), str(path)], capture_output=True, text=True, check=False
    )


@pytest.mark.parametrize(
    "line",
    [
        "Co-Authored-By: Claude <noreply@anthropic.com>",
        "co-authored-by: Codex <codex@example.com>",
        "Claude-Session: abc",
        "See https://claude.ai/code/session_0000",
        "See https://chatgpt.com/codex/tasks/0000",
        "Generated with [Claude Code]",
    ],
)
def test_an_assistant_credit_or_session_link_is_refused(tmp_path: Path, line: str) -> None:
    result = _run(tmp_path, f"fix(graph): a change\n\nBody.\n\n{line}\n")
    assert result.returncode == 1
    assert line in result.stdout


@pytest.mark.parametrize(
    "message",
    [
        "fix(graph): a change\n",
        "docs: a change\n\nCo-authored-by: A Person <person@example.org>\n",
        "docs: say how CLAUDE.md is generated with the tadu rule\n",
    ],
)
def test_an_ordinary_message_is_accepted(tmp_path: Path, message: str) -> None:
    assert _run(tmp_path, message).returncode == 0


def test_lefthook_runs_the_script_on_every_commit_message() -> None:
    configuration = (ROOT / "lefthook.yml").read_text(encoding="utf-8")
    assert "commit-msg:" in configuration
    assert f'"{HOOK.name}":' in configuration
