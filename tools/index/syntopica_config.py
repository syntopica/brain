"""The immutable, resolved configuration consumed by the engines."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class SyntopicaConfig:
    """Validated instance settings; every path is absolute and resolved."""

    data_root: Path
    schema_version: int
    instance_id: str
    pages: tuple[Path, ...]
    sources: Path
    index: Path
    ledger: Path
    archive: Path | None
    brain_path: Path
    clips_path: Path | None
    atrium_path: Path | None
    capture_origin: str | None
    capture_mirror: bool
    runners: Mapping[str, str | None]
    browser: str | None
    api_versions: Mapping[str, int]  # One entry per declared engine.
    configured_paths: tuple[Path, ...] = ()  # Paths whose absence is a finding.
    inbox: Path | None = None
    inbox_repository_url: str | None = None
    screening_scope: str = ""
    desktop_roots: tuple[Path, ...] = ()
    state_paths: tuple[Path, ...] = ()
    shared: tuple[Path, ...] = ()  # Roots of brains other instances also mount.
