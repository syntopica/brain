"""Keep a shared-brain root from swallowing the instance's own pages."""

from collections.abc import Mapping
from pathlib import Path

from tools.index.invalid_syntopica_config_error import InvalidSyntopicaConfigError


def validate_shared_roots(paths: Mapping[tuple[str, ...], tuple[Path, ...]]) -> None:
    """Reject a shared root that contains content only this instance owns.

    Lint does not fail on links left unresolved by shared pages, so a root as
    broad as `.` would turn every broken link of the instance into a warning.
    A mounted brain is a clone inside the data directory; the instance's index,
    sources, ledger and archive never are.

    A root that covers page directories and nothing else is accepted, because
    the pages of a mounted brain are listed in `brain.pages` like any other.
    """
    owned = (("brain", "index"), ("brain", "sources"), ("brain", "ledger"), ("clips", "archive"))
    for field in owned:
        for path in paths.get(field, ()):
            if any(path.is_relative_to(root) for root in paths[("brain", "shared")]):
                raise InvalidSyntopicaConfigError(
                    f"brain.shared contains the instance's own {'.'.join(field)}"
                )
