"""Doctor inspects the data repository itself, with or without an archive."""

import json
from pathlib import Path
from unittest.mock import patch

import pytest

from tests.fixtures.make_data_directory import make_data_directory
from tests.syntopica_git import syntopica_git
from tools.index import load_syntopica_config as load_module
from tools.index.doctor_document import doctor_document

PUBLIC = "https://github.com/syntopica/brain.git"


def _codes(data: Path) -> dict[str, str]:
    return {check["name"]: check["code"] for check in doctor_document(data, {})["checks"]}


@pytest.mark.parametrize("setting", ["url", "pushurl"])
def test_brain_only_instance_with_a_public_remote_is_refused(tmp_path: Path, setting: str) -> None:
    data = make_data_directory(tmp_path, engines=("brain",))
    assert _codes(data)["archive"] == "ok"
    syntopica_git(data, "config", "remote.origin.url", "https://example.test/private.git")
    syntopica_git(data, "config", f"remote.origin.{setting}", PUBLIC)
    assert _codes(data)["archive"] == "public_remote"


@pytest.mark.parametrize("repository", ["data", "archive"])
def test_a_nested_archive_does_not_hide_the_data_repository(
    tmp_path: Path, repository: str
) -> None:
    data = make_data_directory(tmp_path)
    syntopica_git(data / "clips", "init", "--quiet", "--template=")
    assert _codes(data)["archive"] == "ok"
    root = {"data": data, "archive": data / "clips"}[repository]
    syntopica_git(root, "config", "remote.origin.url", PUBLIC)
    assert _codes(data)["archive"] == "public_remote"


def test_an_unparseable_archive_remote_is_a_code_not_a_traceback(tmp_path: Path) -> None:
    data = make_data_directory(tmp_path)
    syntopica_git(data / "clips", "init", "--quiet", "--template=")
    syntopica_git(data / "clips", "config", "remote.origin.url", "https://[broken/repo")
    assert _codes(data)["archive"] == "remote_uninspectable"


@pytest.mark.parametrize("engine", ["brain", "clips", "atrium", "agents", "scribe"])
def test_every_declared_engine_version_is_checked(tmp_path: Path, engine: str) -> None:
    data = make_data_directory(tmp_path)
    checkout = tmp_path / f"engine-{engine}"
    if not checkout.exists():
        checkout.mkdir()
        syntopica_git(checkout, "init", "--quiet", "--template=")
    declared = {"engines": {engine: {"path": f"../engine-{engine}", "apiVersion": 1}}}
    (data / "syntopica.local.json").write_text(json.dumps(declared), encoding="utf-8")
    assert _codes(data)["api"] == "ok"
    declared["engines"][engine]["apiVersion"] = 99
    (data / "syntopica.local.json").write_text(json.dumps(declared), encoding="utf-8")
    assert _codes(data)["api"] == "api_unsupported"


def test_doctor_validates_the_repository_roots_once(tmp_path: Path) -> None:
    data = make_data_directory(tmp_path)
    validate = load_module.validate_syntopica_git_roots
    with patch.object(load_module, "validate_syntopica_git_roots", side_effect=validate) as spy:
        assert _codes(data)["repositories"] == "ok"
    assert spy.call_count == 1
