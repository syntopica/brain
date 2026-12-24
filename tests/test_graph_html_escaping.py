"""Page text reaches graph.html as data, never as markup or script."""

import json
import re
from pathlib import Path

import pytest

from tests.fixtures.make_data_directory import make_data_directory
from tests.tool_paths import TOOLS_ROOT
from tools.graph import build

HOSTILE = "</script><img src=x onerror=alert(1)><b>"


def test_a_title_cannot_close_the_data_block(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    page = f"---\ntitle: {HOSTILE}\ntype: topic\n---\n"
    root = make_data_directory(tmp_path, {"topics/hostile.md": page})
    monkeypatch.setenv("SYNTOPICA_DATA", str(root))

    assert build.main([]) == 0

    html = (root / "brain" / "graph.html").read_text(encoding="utf-8")
    assert html.count("</script>") == 1, "the page title closed the script element"
    block = re.search(r"const DATA = (.*);$", html, re.MULTILINE)
    assert block is not None
    assert "<" not in block.group(1)
    titles = {node["id"]: node["title"] for node in json.loads(block.group(1))["nodes"]}
    assert titles["topics/hostile"] == HOSTILE


def test_the_viewer_never_builds_markup_from_strings() -> None:
    viewer = (TOOLS_ROOT / "graph" / "viewer.html").read_text(encoding="utf-8")
    for sink in ("innerHTML", "outerHTML", "insertAdjacentHTML", "document.write", "onclick="):
        assert sink not in viewer
