"""Which git runs, and what it says about a repository it will not open."""

import os
import shutil
from pathlib import Path
from subprocess import CompletedProcess
from unittest.mock import patch

import pytest

from tests.fixtures.make_data_directory import make_data_directory
from tests.syntopica_git import syntopica_git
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


@pytest.mark.parametrize("key", ["core.excludesFile", "core.hooksPath", "include.path"])
def test_a_home_path_in_the_repository_configuration_is_expanded(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, key: str
) -> None:
    """Without a home directory Git stops, and the data was called no worktree."""
    data = make_data_directory(tmp_path)
    syntopica_git(data, "config", key, "~" + "/absent")
    monkeypatch.setenv("HOME", str(tmp_path / "someone"))
    assert load_syntopica_config(data, {}).data_root == data


def test_the_global_configuration_stays_unread(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    data = make_data_directory(tmp_path)
    home = tmp_path / "someone"
    (home / ".config/git").mkdir(parents=True)
    for name in (".gitconfig", ".config/git/config"):
        (home / name).write_text('[remote "leaked"]\n\turl = x\n', encoding="utf-8")
    monkeypatch.setenv("HOME", str(home))
    assert run_syntopica_git(data, ("remote",)).stdout == ""


@pytest.mark.parametrize("base", ["home", "git"])
def test_repository_include_with_spaces_resolves_from_its_base(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, base: str
) -> None:
    data = make_data_directory(tmp_path / "instance with spaces")
    home = tmp_path / "fake home"
    home.mkdir()
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.chdir(tmp_path)

    name = "included settings"
    directory = home if base == "home" else data / ".git"
    (directory / name).write_text("[fixture]\n\tmarker = loaded\n", encoding="utf-8")
    syntopica_git(data, "config", "include.path", f"~/{name}" if base == "home" else name)

    assert load_syntopica_config(data, {}).data_root == data
    # Git silently skips missing includes, so loading alone cannot prove resolution.
    result = run_syntopica_git(data, ("config", "--includes", "--get", "fixture.marker"))
    assert result.stdout == "loaded\n"
