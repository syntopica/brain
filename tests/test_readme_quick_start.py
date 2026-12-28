"""The README's quick start runs as written and prints what it shows."""

import os
import re
import subprocess
from pathlib import Path

from tests.fixtures.readme_quick_start import readme_quick_start

ROOT = Path(__file__).resolve().parents[1]


def test_quick_start(tmp_path: Path) -> None:
    # The reader clones brain into an empty directory and works beside it.
    (tmp_path / "brain").symlink_to(ROOT)
    env = {
        name: value
        for name, value in os.environ.items()
        if not name.startswith(("GIT_", "SYNTOPICA_", "CAPTURE_"))
    } | {"HOME": str(tmp_path)}
    directory = tmp_path

    def run(script: str) -> str:
        # `pwd` last, so a `cd` in one block carries to the next.
        result = subprocess.run(
            ["bash", "-ec", f"{script}\npwd"],
            cwd=directory,
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )
        assert result.returncode == 0, f"{script}\n{result.stdout}{result.stderr}"
        return result.stdout

    blocks = readme_quick_start(ROOT / "README.md")
    assert {language for language, _ in blocks} == {"bash", "console"}
    for language, body in blocks:
        if language == "bash":
            directory = Path(run(body).splitlines()[-1])
            continue
        for step in re.split(r"^\$ ", body, flags=re.MULTILINE)[1:]:
            command, _, shown = step.partition("\n")
            printed = "\n".join(run(command).splitlines()[:-1])
            # `...` in the README stands for the reader's own path.
            pattern = ".*".join(map(re.escape, shown.rstrip("\n").split("...")))
            assert re.fullmatch(pattern, printed), f"{command}\n{printed}"
