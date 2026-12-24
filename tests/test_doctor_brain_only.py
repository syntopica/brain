"""A brain-only instance is not asked for files only the clips engine reads."""

import shutil
from pathlib import Path
from unittest.mock import patch

import pytest

from tests.fixtures.make_data_directory import make_data_directory
from tools.index.doctor_report import doctor_report


@pytest.mark.parametrize(("engines", "status"), [(("brain",), 0), (("brain", "clips"), 1)])
def test_sender_lists_and_aliases_are_required_only_with_clips(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], engines: tuple[str, ...], status: int
) -> None:
    root = make_data_directory(tmp_path, engines=engines)
    shutil.rmtree(root / ".config")
    with patch("tools.index.doctor_executables.required_executables", return_value=()):
        assert doctor_report(root, {}) == status
    assert ("newsletter-accepted.json" in capsys.readouterr().out) == bool(status)
