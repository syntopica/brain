"""A tracked configuration that is a symlink into the instance."""

from pathlib import Path

from tests.syntopica_test_directory import syntopica_test_directory
from tools.index.load_syntopica_config import load_syntopica_config


def test_defaults_stay_at_the_data_root_when_the_config_is_a_symlink(tmp_path: Path) -> None:
    """Declared paths follow the real file; a default was declared by no file."""
    root, _ = syntopica_test_directory(tmp_path)
    settings = root / "settings"
    settings.mkdir()
    link = root / "syntopica.config.json"
    text = link.read_text(encoding="utf-8").replace('"../engine-', '"../../engine-')
    (settings / "tracked.json").write_text(text, encoding="utf-8")
    link.unlink()
    link.symlink_to("settings/tracked.json")
    config = load_syntopica_config(root, {})
    assert config.pages == (settings / "brain/notes",)
    assert config.archive == root / "clips"
    assert root / "atrium" in config.state_paths
