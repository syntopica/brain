"""Which git runs, and what it says about a repository it will not open."""

import os
import shutil
from pathlib import Path
from subprocess import CompletedProcess
from unittest.mock import patch

import pytest

from tests.fixtures.make_data_directory import make_data_directory
from tools.index.invalid_syntopica_config_error import InvalidSyntopicaConfigError
from tools.index.load_syntopica_config import load_syntopica_config
from tools.index.run_syntopica_git import run_syntopica_git


def test_git_is_the_one_on_the_callers_path(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A git outside the system directories is the only one on some machines."""
    fake = tmp_path / "bin/git"
    fake.parent.mkdir()
    fake.write_text("#!/bin/sh\necho callers-git\n", encoding="utf-8")
    fake.chmod(0o755)
    monkeypatch.setenv("PATH", str(fake.parent))
    assert run_syntopica_git(tmp_path, ("remote",)).stdout == "callers-git\n"


@pytest.mark.skipif(shutil.which("git", path=os.defpath) is None, reason="no system git here")
def test_a_narrow_path_falls_back_to_the_system_git(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("PATH", str(tmp_path))
    assert run_syntopica_git(tmp_path, ("--version",)).stdout.startswith("git version")


def test_no_git_at_all_is_named(tmp_path: Path) -> None:
    with (
        patch("tools.index.run_syntopica_git.shutil.which", return_value=None),
        pytest.raises(InvalidSyntopicaConfigError, match="Cannot find git"),
    ):
        run_syntopica_git(tmp_path, ("remote",))


def test_a_repository_of_another_user_is_not_called_a_missing_worktree(tmp_path: Path) -> None:
    data = make_data_directory(tmp_path)
    refusal = CompletedProcess(
        [], 128, stdout="", stderr="fatal: detected dubious ownership in repository at 'x'\n"
    )
    with (
        patch("tools.index.validate_syntopica_git_roots.run_syntopica_git", return_value=refusal),
        pytest.raises(InvalidSyntopicaConfigError, match="belongs to another user"),
    ):
        load_syntopica_config(data, {})
