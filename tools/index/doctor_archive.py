"""Refuse public engine remotes on the repositories that hold private data."""

from pathlib import Path

from tools.index.doctor_public_remote import doctor_public_remote
from tools.index.run_syntopica_git import run_syntopica_git


def doctor_archive(data_root: Path, archive: Path | None) -> tuple[bool, str, str]:
    """Inspect every raw and rewritten fetch/push URL without displaying it.

    The data repository is inspected on every instance, and the clips archive
    too because it can be a repository nested inside it. This compares
    identities and asks no server: a pass does not mean the remote is private.
    """
    urls: list[str] = []
    for root in (data_root,) if archive is None else (data_root, archive):
        raw = run_syntopica_git(
            root, ("config", "--includes", "--null", "--get-regexp", r"^remote\..*\.(url|pushurl)$")
        )
        remotes = run_syntopica_git(root, ("remote",))
        if raw.returncode not in {0, 1} or remotes.returncode:
            return False, "archive: cannot inspect remotes", "remote_uninspectable"
        urls += [entry.partition("\n")[2] for entry in raw.stdout.split("\0") if "\n" in entry]
        for remote in remotes.stdout.splitlines():
            for options in (("--all",), ("--push", "--all")):
                result = run_syntopica_git(root, ("remote", "get-url", *options, "--", remote))
                if result.returncode:
                    return False, "archive: cannot resolve remotes", "remote_unresolvable"
                urls += result.stdout.splitlines()
    if any(doctor_public_remote(url) for url in urls):
        return False, "archive: public engine remote refused", "public_remote"
    return True, "archive: no public engine remote", "ok"
