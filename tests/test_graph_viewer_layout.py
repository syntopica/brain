"""The viewer's layout stays on the canvas, run with its own code under node."""

import re
import shutil
import subprocess

import pytest

from tests.tool_paths import TOOLS_ROOT

_VIEWER = (TOOLS_ROOT / "graph/viewer.html").read_text(encoding="utf-8")
# A fixed generator, so a failure is the same failure on every run.
_HARNESS = """
let seed = 7;
const random = () => (seed = (seed * 48271) % 2147483647) / 2147483647;
const drag = { node: null };
const nodes = [...Array(100)].map(() =>
  ({ x: (random() - .5) * 600, y: (random() - .5) * 600, vx: 0, vy: 0 }));
const pick = () => nodes[Math.floor(random() * nodes.length)];
const edges = [...Array(300)].map(() => [pick(), pick()]).filter(([a, b]) => a !== b);
/*LAYOUT*/
for (let i = 0; i < 300; i++) step();
const far = Math.max(...nodes.map(n => Math.hypot(n.x, n.y)));
console.log(Number.isFinite(far) && far < 5000 ? 'on canvas' : `lost: ${far}`);
"""


@pytest.mark.skipif(shutil.which("node") is None, reason="node is not installed")
def test_a_linked_wiki_of_a_hundred_pages_stays_on_the_canvas() -> None:
    """Every coordinate used to overflow within seconds, leaving it blank."""
    layout = re.search(r"const MAX_SPEED.*?\n      \}\n", _VIEWER, re.DOTALL)
    assert layout is not None
    script = _HARNESS.replace("/*LAYOUT*/", layout.group(0))
    result = subprocess.run(["node", "-e", script], capture_output=True, text=True, check=True)
    assert result.stdout.strip() == "on canvas"


def test_a_label_is_the_page_name_at_any_depth() -> None:
    """The second path segment named the directory of a nested page."""
    assert "n.id.split('/').pop()" in _VIEWER
    assert "n.id.split('/')[1]" not in _VIEWER
