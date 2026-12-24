"""Recognize the public engine repository identities across Git URL forms."""

import re
from collections.abc import Mapping
from typing import cast
from urllib.parse import unquote, urlsplit

from tools.index.syntopica_config_schema import SYNTOPICA_CONFIG_SCHEMA


def doctor_public_remote(value: str) -> bool:
    """Match HTTPS, SSH, scp and git transport URLs without rendering them.

    Every engine the schema names is public under the same organisation, so the
    identities come from the schema and a new engine needs no second edit.
    """
    normalized = re.sub(
        r"^(?:[^/@]+@)?((?:www\.|ssh\.)?github\.com\.?):",
        r"ssh://\1/",
        value,
        flags=re.IGNORECASE,
    )
    parsed = urlsplit(normalized)
    host = (parsed.hostname or "").lower().removesuffix(".")
    properties = cast(Mapping[str, Mapping[str, object]], SYNTOPICA_CONFIG_SCHEMA["properties"])
    engines = cast(Mapping[str, object], properties["engines"]["properties"])
    return host in {"github.com", "www.github.com", "ssh.github.com"} and unquote(
        parsed.path
    ).strip("/").lower().removesuffix(".git") in {f"syntopica/{name}" for name in engines}
