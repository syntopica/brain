"""Compressed image bytes are not text, and must not trip the instance guard."""

from pathlib import Path

from tests.tracked_text import tracked_text

# Assembled from parts because this file is scanned like any other.
HOME_SHAPE = "~" + "/9"


def test_a_png_is_not_read_as_text(tmp_path: Path) -> None:
    image = tmp_path / "image.png"
    image.write_bytes(b"\x89PNG\r\n\x1a\n\x00 " + HOME_SHAPE.encode())
    assert tracked_text(image) == ""


def test_a_text_file_named_png_is_still_read(tmp_path: Path) -> None:
    disguised = tmp_path / "notes.png"
    disguised.write_text(HOME_SHAPE, encoding="utf-8")
    assert tracked_text(disguised) == HOME_SHAPE
