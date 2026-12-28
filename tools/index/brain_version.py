"""The version this checkout declares."""

import tomllib
from pathlib import Path


def brain_version() -> str:
    """Read from pyproject.toml: brain runs from its checkout, installed or not."""
    pyproject = Path(__file__).resolve().parents[2] / "pyproject.toml"
    return str(tomllib.loads(pyproject.read_text(encoding="utf-8"))["project"]["version"])
