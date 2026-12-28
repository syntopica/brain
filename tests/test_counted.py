"""A count of one takes the singular noun."""

from tools.index.counted import counted


def test_only_one_is_singular() -> None:
    assert [counted(n, "page") for n in (0, 1, 2)] == ["0 pages", "1 page", "2 pages"]
