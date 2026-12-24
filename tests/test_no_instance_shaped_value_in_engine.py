"""Fail on text shaped like instance data, with no private input.

The private scan needs a pattern file that CI cannot hold. This one needs
nothing, so it runs everywhere, over every tracked file, every tracked name and
every commit message about to be published. Samples below are assembled from
parts because this file is scanned like any other.
"""

from pathlib import Path

import pytest

from tests.find_instance_shapes import find_instance_shapes
from tests.load_shape_allowlist import load_shape_allowlist
from tests.publishable_range import publishable_range
from tests.tracked_files import tracked_files
from tests.tracked_text import tracked_text
from tests.unpublished_commits import unpublished_commits

ROOT = Path(__file__).resolve().parents[1]
ALLOWED = load_shape_allowlist(ROOT / "tests" / "instance_shape_allowlist.toml")


def test_no_tracked_file_or_name_carries_an_instance_shape() -> None:
    names = tracked_files(ROOT)
    assert names, "no tracked files to scan: the guard would pass vacuously"
    found = [f"file name: {shape}" for shape in find_instance_shapes("\n".join(names), ALLOWED)]
    for name in names:
        shapes = find_instance_shapes(tracked_text(ROOT / name), ALLOWED)
        found += [f"{name}: {shape}" for shape in shapes]
    assert not found, "Instance-shaped values:\n" + "\n".join(found)


def test_no_unpublished_commit_message_carries_an_instance_shape() -> None:
    commit_range = publishable_range(ROOT)
    if commit_range is None:
        pytest.skip("no origin/main to compare with and SYNTOPICA_COMMIT_RANGE is unset")
    found = [
        f"{commit.sha}: {shape}"
        for commit in unpublished_commits(ROOT, commit_range)
        # An update bot's message links the release notes of what it updates.
        if not any("[bot]" in identity for identity in commit.identities)
        for shape in find_instance_shapes(commit.message, ALLOWED)
    ]
    assert not found, "Instance-shaped values in commit messages:\n" + "\n".join(found)


@pytest.mark.parametrize(
    "sample",
    [
        "/Us" + "ers/someone/notes",
        "see /ho" + "me/someone/.config",
        "run ~" + "/bin/tool now",
        "someone@" + "corp.dev",
        "git@" + "git.corp.dev:team/tool",
        "op:/" + "/Vault/Item/field",
        "10.1." + "2.3",
        "192.168." + "1.20:8080",
        "172.20." + "0.1",
        "100.101." + "2.3",
        "ssh box." + "local",
        "http://wiki.corp." + "internal/page",
        "https://github" + ".com/someone/private-notes",
        "git@github" + ".com:someone/private-notes.git",
        "ssh://git" + "@ssh.github" + ".com:443/someone/private-notes.git",
        "Found mounting Some" + "-Lab/brain-notes today",
    ],
)
def test_each_shape_is_found(sample: str) -> None:
    assert find_instance_shapes(sample, ALLOWED)


@pytest.mark.parametrize(
    "sample",
    [
        "https://github.com/syntopica/clips.git",
        "git@github.com:Syntopica/Brain.git",
        "ssh://git@ssh.github.com:443/syntopica/brain.git",
        "me@example.test",
        "123+someone@users.noreply.github.com",
        "/Users/<name>/ and /home/<name>/ and a leading `~/`",
        "`op://` references",
        "syntopica.local.json",
        "version 10.1.2, 110.1.2.3 and 172.40.0.1",
        "notes/some-page, CI/CD, and/or, tools/graph/build.py",
        "uses: actions/checkout@3d3c42e5",
    ],
)
def test_public_text_is_not_found(sample: str) -> None:
    assert find_instance_shapes(sample, ALLOWED) == []


def test_a_link_target_and_a_utf_16_file_are_read(tmp_path: Path) -> None:
    home = "/Us" + "ers/someone/notes"
    (tmp_path / "link").symlink_to(home)
    (tmp_path / "wide.txt").write_text(home, encoding="utf-16")
    for name in ("link", "wide.txt"):
        assert find_instance_shapes(tracked_text(tmp_path / name), ALLOWED), name


@pytest.mark.parametrize("entry", ['value = "x"', 'value = "x"\nreason = " "', 'reason = "why"'])
def test_an_exemption_needs_a_value_and_a_reason(tmp_path: Path, entry: str) -> None:
    path = tmp_path / "allowlist.toml"
    path.write_text(f"[[allow]]\n{entry}\n", encoding="utf-8")
    with pytest.raises(ValueError, match="has no"):
        load_shape_allowlist(path)
