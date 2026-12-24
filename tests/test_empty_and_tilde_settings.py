"""Settings that would otherwise resolve to a place nobody named."""

import json
from pathlib import Path

import pytest

from tests.syntopica_test_directory import syntopica_test_directory
from tools.index.invalid_syntopica_config_error import InvalidSyntopicaConfigError
from tools.index.load_syntopica_config import load_syntopica_config

# Nothing expands a tilde, so it would name a directory called `~`.
TILDE = "~" + "/browser"


@pytest.mark.parametrize(
    ("section", "value"),
    [
        ("projects", {"roots": [""]}),
        ("browser", {"executable": ""}),
        ("browser", {"executable": TILDE}),
    ],
)
def test_the_configuration_file_is_refused(tmp_path: Path, section: str, value: object) -> None:
    root, _ = syntopica_test_directory(tmp_path)
    (root / "syntopica.local.json").write_text(json.dumps({section: value}), encoding="utf-8")
    with pytest.raises(InvalidSyntopicaConfigError, match=rf"configuration\.{section}\."):
        load_syntopica_config(root, {})


@pytest.mark.parametrize("value", ["", TILDE])
def test_the_browser_override_is_refused(tmp_path: Path, value: str) -> None:
    root, _ = syntopica_test_directory(tmp_path)
    with pytest.raises(InvalidSyntopicaConfigError, match=r"browser\.executable"):
        load_syntopica_config(root, {"CLIPS_HEADLESS_BROWSER": value})
