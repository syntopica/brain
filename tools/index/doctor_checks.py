"""Run every available configuration check once, for any presentation."""

from collections.abc import Mapping
from pathlib import Path

from tools.index.doctor_api import doctor_api
from tools.index.doctor_archive import doctor_archive
from tools.index.doctor_credentials import doctor_credentials
from tools.index.doctor_executables import doctor_executables
from tools.index.doctor_paths import doctor_paths
from tools.index.doctor_retrieval import doctor_retrieval
from tools.index.git_inspection_timeout_error import GitInspectionTimeoutError
from tools.index.invalid_syntopica_config_error import InvalidSyntopicaConfigError
from tools.index.load_syntopica_config import load_syntopica_config


def doctor_checks(
    root: Path, environ: Mapping[str, str], skip: frozenset[str] = frozenset()
) -> tuple[tuple[bool, str, str], ...]:
    """Each check as `(passed, credential-free message, fixed code)`.

    The check's name is the message up to its first colon. A configuration that
    cannot load ends the run with that one failing check, because every other
    check reads the configuration. A check named in `skip` is not run: it
    passes with code `skipped`.
    """
    try:
        config = load_syntopica_config(root, environ)
    except GitInspectionTimeoutError:
        return ((False, "configuration: Git inspection timed out", "git_inspection_timeout"),)
    except InvalidSyntopicaConfigError as error:
        return ((False, f"configuration: {error}", "config_invalid"),)
    except (OSError, ValueError):
        return (
            (
                False,
                "configuration: invalid paths, repository identities, remotes or settings",
                "config_invalid",
            ),
        )
    checks: tuple[tuple[bool, str, str], ...] = (
        (True, "configuration: valid", "ok"),
        doctor_paths(config),
        # The load refuses roots that are not independent repositories, so there
        # is nothing left to check; repeating it doubled the git processes.
        (True, "repositories: valid Git identities", "ok"),
        doctor_retrieval(config),
        doctor_api(config),
        (True, "executables: skipped", "skipped")
        if "executables" in skip
        else doctor_executables(config, environ),
        (True, "credentials: skipped", "skipped")
        if "credentials" in skip
        else doctor_credentials(config, environ),
    )
    try:
        return (*checks, doctor_archive(config.data_root, config.archive))
    except GitInspectionTimeoutError:
        return (*checks, (False, "archive: Git inspection timed out", "git_inspection_timeout"))
    except (InvalidSyntopicaConfigError, ValueError):
        # ValueError: a nested archive's remote that is not a parseable URL.
        return (*checks, (False, "archive: cannot inspect remotes", "remote_uninspectable"))
