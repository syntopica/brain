"""Find text shaped like instance data, whatever the instance is."""

import re
from collections.abc import Iterable
from fnmatch import fnmatchcase

_SHAPES = {
    "home path": re.compile(r"/(?:Users|home)/[A-Za-z0-9][\w.-]*|(?<![\w./~])~/[\w.][\w./-]*"),
    "email address": re.compile(r"[\w.+-]+@[A-Za-z0-9][\w.-]*\.[A-Za-z]{2,}"),
    "secret reference": re.compile(r"op://\w[^\s\"'`)]*"),
    # RFC 1918, plus the shared range that overlay networks hand out.
    "private address": re.compile(
        r"(?<![\d.])(?:10\.\d{1,3}|192\.168|172\.(?:1[6-9]|2\d|3[01])"
        r"|100\.(?:6[4-9]|[7-9]\d|1[01]\d|12[0-7]))\.\d{1,3}\.\d{1,3}(?![\d.]*\d)"
    ),
    "private hostname": re.compile(
        r"(?<![\w.-])[\w-]+(?:\.[\w-]+)*\.(?:local|internal)\b(?!\.?\w)"
    ),
    "GitHub repository": re.compile(
        r"github\.com(?::\d+(?=/))?[:/]([A-Za-z0-9][\w-]*/[A-Za-z0-9][\w.-]*)", re.IGNORECASE
    ),
    # A repository named in prose has no host. Bare `a/b` is also every page id
    # and path in the tree, so only the unmistakable form counts: an owner in
    # mixed case, with a hyphen on either side of the slash. Ordinary lowercase
    # names are left to the private pattern scan.
    "repository name": re.compile(
        r"(?<![\w./-])(?=[\w-]*[a-z])(?=[\w-]*[A-Z])(?=[\w-]*-|[\w-]+/[\w.]*-)"
        r"[A-Za-z0-9][A-Za-z0-9-]*/[A-Za-z0-9][\w.-]*(?![\w/])"
    ),
}


def find_instance_shapes(text: str, allowed: Iterable[str]) -> list[str]:
    """Return `shape: value` for every match no allowed glob covers."""
    globs = tuple(allowed)
    found = []
    for shape, pattern in _SHAPES.items():
        for match in pattern.finditer(text):
            value = match.group(match.lastindex or 0).rstrip(".")
            if not any(fnmatchcase(value.lower(), glob) for glob in globs):
                found.append(f"{shape}: {value}")
    return found
