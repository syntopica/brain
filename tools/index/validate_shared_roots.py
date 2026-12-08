"""Keep a shared-brain root from swallowing the instance's own pages."""

from pathlib import Path

from tools.index.invalid_syntopica_config_error import InvalidSyntopicaConfigError


def validate_shared_roots(shared: tuple[Path, ...], index: Path) -> None:
    """Reject a shared root that contains the instance's index.

    Lint does not fail on links left unresolved by shared pages, so a root as
    broad as `.` would turn every broken link of the instance into a warning.
    A mounted brain is a clone inside the data directory; the index never is.
    """
    if any(index.is_relative_to(root) for root in shared):
        raise InvalidSyntopicaConfigError("brain.shared contains the instance's own index")
