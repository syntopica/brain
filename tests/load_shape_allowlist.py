"""Read the tracked exemptions to the instance-shape scan."""

import tomllib
from pathlib import Path


def load_shape_allowlist(path: Path) -> tuple[str, ...]:
    """Return the allowed globs, refusing any entry that does not say why."""
    entries = tomllib.loads(path.read_text(encoding="utf-8")).get("allow", [])
    for entry in entries:
        if not str(entry.get("value", "")).strip():
            raise ValueError(f"{path.name}: an entry has no value")
        if not str(entry.get("reason", "")).strip():
            raise ValueError(f"{path.name}: {entry['value']} has no reason")
    return tuple(entry["value"].lower() for entry in entries)
