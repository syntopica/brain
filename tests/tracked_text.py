"""Read a tracked entry as the text a scan has to see."""

import codecs
import os
from pathlib import Path


def tracked_text(path: Path) -> str:
    """Return a file's text, or a symbolic link's target.

    Git publishes the target of a link rather than what it points at, and a
    UTF-16 file read as UTF-8 has a null between every two letters, which hides
    each value from every pattern. A PNG has no text to read: its compressed
    bytes match a short pattern such as a home path by chance.
    """
    if path.is_symlink():
        return os.readlink(path)
    data = path.read_bytes()
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return ""
    if data.startswith((codecs.BOM_UTF16_LE, codecs.BOM_UTF16_BE)):
        return data.decode("utf-16", errors="replace")
    return data.decode("utf-8", errors="replace")
