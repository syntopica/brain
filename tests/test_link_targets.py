"""Which text in a page body is a wikilink, one row per form that was misread."""

import pytest

from tools.index.link_targets import link_targets

_CASES = {
    "plain": ("see [[notes/a]]", ["notes/a"]),
    "alias": ("[[notes/a|the page]]", ["notes/a"]),
    "anchor": ("[[notes/a#part]]", ["notes/a"]),
    "padded": ("[[ notes/a ]]", ["notes/a"]),
    "repeated, in order": ("[[b]] [[a]] [[b]]", ["b", "a", "b"]),
    "unclosed before a real link": ("an open [[ and then [[notes/a]]", ["notes/a"]),
    "never closed": ("an open [[notes/a and nothing else", []),
    "escaped pipe in a table": (r"| [[notes/a\|A]] | [[bare\|B]] |", ["notes/a", "bare"]),
    "inline span": ("write `[[notes/a]]` but mean [[notes/b]]", ["notes/b"]),
    "stray backtick, link in a later paragraph": (
        "a stray ` here\n\n[[notes/a]]\n\nand ` there",
        ["notes/a"],
    ),
    "backtick fence": ("```\n[[notes/a]]\n```\n[[notes/b]]", ["notes/b"]),
    "tilde fence": ("~~~ text\n[[notes/a]]\n~~~\n[[notes/b]]", ["notes/b"]),
    "tilde fence holding backticks": ("~~~\n```\n[[notes/a]]\n~~~\n[[notes/b]]", ["notes/b"]),
    "four backticks holding three": (
        "````\n```\n[[notes/a]]\n```\n[[notes/c]]\n````\n[[notes/b]]",
        ["notes/b"],
    ),
    "fence closed by a longer one": ("```\n[[notes/a]]\n`````\n[[notes/b]]", ["notes/b"]),
    "marker with text does not close": ("```\n``` x\n[[notes/a]]\n```\n[[notes/b]]", ["notes/b"]),
    "indented fence": ("- item\n  ```\n  [[notes/a]]\n  ```\n  [[notes/b]]", ["notes/b"]),
    "fence on a list marker": ("1. ```sh\n   [[notes/a]]\n   ```\n[[notes/b]]", ["notes/b"]),
    "fence on a bullet": ("- ~~~\n  [[notes/a]]\n  ~~~\n[[notes/b]]", ["notes/b"]),
    "fence in a quote": ("> ```\n> [[notes/a]]\n> ```\n[[notes/b]]", ["notes/b"]),
    "ordered item in a quote, longer closer": (
        "[[before]]\n> 12) ````sh\n>     ```\n>     [[hidden]]\n>     `````\n> [[after]]\n[[end]]",
        ["before", "after", "end"],
    ),
    "inner quote ends before outer quote": (
        ">> ~~~\n>> [[hidden]]\n> [[outer]]\n[[end]]",
        ["outer", "end"],
    ),
    "bullet ends inside a continuing quote": (
        "> - ```\n>   [[hidden]]\n> - [[next]]\n[[end]]",
        ["next", "end"],
    ),
    "quote leaves its ordered item": (
        "1. > ~~~\n   > [[hidden]]\n> [[outside]]",
        ["outside"],
    ),
    "extra quote marker is literal code": (
        "> ~~~~\n>> ~~~~\n> [[hidden]]\n> ~~~~\n> [[after]]",
        ["after"],
    ),
    "quote ends its open fence": ("> ```\n> [[notes/a]]\n\n[[notes/b]]", ["notes/b"]),
    "item ends its open fence": ("- ```\n  [[notes/a]]\n\n[[notes/b]]", ["notes/b"]),
    "quoted marker inside a fence": ("```\n> ```\n[[notes/a]]\n```\n[[notes/b]]", ["notes/b"]),
    "span on one line is not a fence": ("```x```\n[[notes/a]]", ["notes/a"]),
    "span of two backticks": ("``[[notes/a]]`` but [[notes/b]]", ["notes/b"]),
    "span of two quoting one": ("`` a ` [[notes/a]] `` [[notes/b]]", ["notes/b"]),
    "runs of different lengths": ("`` stray [[notes/a]] ` stray", ["notes/a"]),
    "split across lines": ("[[notes/a\nb]] and [[notes/c]]", ["notes/c"]),
}


@pytest.mark.parametrize(("body", "expected"), _CASES.values(), ids=_CASES.keys())
def test_link_targets(body: str, expected: list[str]) -> None:
    assert link_targets(body) == expected
