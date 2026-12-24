"""Keep instance identifiers out of the reusable engine."""

import os
import subprocess
from pathlib import Path

import pytest

from tests.private_matches import private_matches
from tests.private_pattern_file import private_pattern_file
from tests.publishable_range import publishable_range
from tests.tracked_files import tracked_files
from tests.unpublished_commits import unpublished_commits

ROOT = Path(__file__).resolve().parents[1]

# Every tracked file is scanned. An explicit path list was tried first and
# failed the way path lists do: it named the pre-split monorepo layout
# (`tools/clips/src`, `tools/capture`, `tools/sessions`, ...), seven of whose
# eleven entries stopped existing when the engine was split out. `git ls-files`
# reports nothing for a path that is gone, so the guard kept passing while
# covering four directories and none of `bin/`, `docs/`, `schema/`, the root
# documents, or `tools/office`, which arrived later. A list that silently stops
# matching is worse than no list, because it reads as a green check.
ALLOWED = frozenset(
    {
        # The copyright holder is the author, which is what a LICENSE is for.
        "LICENSE",
        # Both name the codeality-py dependency, which is published on PyPI
        # under its original scope. A package name is not instance data, and
        # renaming a published distribution is a separate decision. This file
        # deliberately does not spell that name: it is scanned like every
        # other, and exempting the guard from itself would be the one hole
        # nothing else can catch.
        "pyproject.toml",
        "uv.lock",
    }
)


def _patterns() -> Path:
    patterns = private_pattern_file()
    if patterns is None:
        pytest.skip("SYNTOPICA_PERSONAL_DATA_PATTERNS is unset")
    return patterns


def test_no_personal_identifier_in_engine() -> None:
    patterns = _patterns()
    files = [name for name in tracked_files(ROOT) if name not in ALLOWED]
    assert files, "no tracked files to scan: the guard would pass vacuously"
    assert not private_matches(patterns, "\n".join(files)), "Personal identifiers in file names"
    # The files are named and the match is not: this output is often pasted.
    matches = [
        name
        for name in files
        if private_matches(patterns, (ROOT / name).read_text(encoding="utf-8", errors="replace"))
    ]
    assert not matches, f"Personal identifiers in {len(matches)} files:\n" + "\n".join(matches)


def test_no_personal_identifier_in_an_unpublished_commit_message() -> None:
    patterns = _patterns()
    commit_range = publishable_range(ROOT)
    if commit_range is None:
        pytest.skip("no origin/main to compare with and SYNTOPICA_COMMIT_RANGE is unset")
    matches = [
        commit.sha
        for commit in unpublished_commits(ROOT, commit_range)
        if private_matches(patterns, commit.message)
    ]
    assert not matches, "Personal identifiers in the message of: " + ", ".join(matches)


def test_unpublished_commits_use_an_identity_the_history_already_carries() -> None:
    """Catch a commit made with another client's address before it is permanent.

    It runs with the patterns because it speaks for their holder: a first-time
    contributor has a new identity by definition.
    """
    _patterns()
    commit_range = publishable_range(ROOT)
    if commit_range is None:
        pytest.skip("no origin/main to compare with and SYNTOPICA_COMMIT_RANGE is unset")
    published = {
        identity
        for commit in unpublished_commits(ROOT, commit_range.split("..", 1)[0])
        for identity in commit.identities
    }
    unknown = [
        commit.sha
        for commit in unpublished_commits(ROOT, commit_range)
        if not commit.identities <= published
    ]
    assert not unknown, "Commits by an identity origin/main does not carry: " + ", ".join(unknown)


@pytest.mark.parametrize(("content", "problem"), [("", "empty file"), ("a\n\nb\n", "blank line")])
def test_a_pattern_file_that_cannot_do_its_job_is_an_error(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, content: str, problem: str
) -> None:
    path = tmp_path / "patterns.txt"
    path.write_text(content, encoding="utf-8")
    monkeypatch.setenv("SYNTOPICA_PERSONAL_DATA_PATTERNS", str(path))
    with pytest.raises(ValueError, match=problem):
        private_pattern_file()


@pytest.mark.parametrize(
    ("environment", "expected"),
    [
        ({}, 1),
        ({"SYNTOPICA_PERSONAL_DATA_PATTERNS": "/does/not/exist"}, 1),
        ({"SYNTOPICA_GUARD_WAIVED": "1"}, 0),
        ({"SYNTOPICA_PERSONAL_DATA_PATTERNS": __file__}, 0),
    ],
)
def test_a_push_without_patterns_needs_an_explicit_waiver(
    environment: dict[str, str], expected: int
) -> None:
    script = ROOT / ".lefthook" / "require-private-patterns.sh"
    result = subprocess.run(
        ["bash", str(script)],
        env={"PATH": os.defpath, **environment},
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == expected, result.stderr
    assert ("SYNTOPICA_GUARD_WAIVED=1" in result.stderr) == (
        "SYNTOPICA_PERSONAL_DATA_PATTERNS" not in environment or expected == 1
    )


def test_the_push_hook_asks_for_the_patterns_before_the_gate() -> None:
    hooks = (ROOT / "lefthook.yml").read_text(encoding="utf-8")
    push = hooks[hooks.index("pre-push:") :]
    assert push.index("require-private-patterns.sh") < push.index("codeality-py gate")
