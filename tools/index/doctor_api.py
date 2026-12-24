"""Check the engine protocol versions supported by this installation."""

from tools.index.syntopica_config import SyntopicaConfig


def doctor_api(config: SyntopicaConfig) -> tuple[bool, str, str]:
    """Every declared engine currently implements protocol version one."""
    if all(version == 1 for version in config.api_versions.values()):
        return True, "api: supported", "ok"
    return False, "api: unsupported engine version", "api_unsupported"
