"""Free-text settings may quote a link; no setting may carry a login."""

import json
from pathlib import Path

import pytest

from tests.fixtures.make_data_directory import make_data_directory
from tools.index.invalid_syntopica_config_error import InvalidSyntopicaConfigError
from tools.index.load_syntopica_config import load_syntopica_config
from tools.index.syntopica_config import SyntopicaConfig


def _load(tmp_path: Path, section: str, key: str, value: str) -> SyntopicaConfig:
    data = make_data_directory(tmp_path)
    (data / "syntopica.local.json").write_text(json.dumps({section: {key: value}}))
    return load_syntopica_config(data, {})


@pytest.mark.parametrize(
    "prose",
    [
        "Interests: compilers, see https://example.test/guide. Why? Because.",
        "see https://example.test/guide?page=2#intro",
        "me@example.test: likes compilers",
        "Interests:\nhttps://example.test/a?b=c\nssh://git@example.test/repo",
    ],
)
@pytest.mark.parametrize(
    ("section", "key"), [("capture", "screeningScope"), ("newsletter", "triageProfile")]
)
def test_prose_that_quotes_a_link_loads(tmp_path: Path, section: str, key: str, prose: str) -> None:
    config = _load(tmp_path, section, key, prose)
    if key == "screeningScope":
        assert config.screening_scope == prose


@pytest.mark.parametrize(
    "value",
    [
        "https://user:synthetic-secret@example.test/repo",
        " https://synthetic-secret@example.test/repo\n",
        "https://example.test/repo?token=synthetic-secret",
        "synthetic-secret@example.test:repo.git",
        "clone https://user:synthetic-secret@example.test/repo first",
    ],
)
@pytest.mark.parametrize(
    ("section", "key"), [("clips", "inboxRepositoryUrl"), ("newsletter", "triageProfile")]
)
def test_a_login_is_refused_in_a_url_and_in_prose(
    tmp_path: Path, section: str, key: str, value: str
) -> None:
    with pytest.raises(InvalidSyntopicaConfigError) as error:
        _load(tmp_path, section, key, value)
    assert "synthetic-secret" not in str(error.value)
