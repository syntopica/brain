"""A count with its noun, singular only for exactly one."""


def counted(count: int, noun: str) -> str:
    """`1 page`, `0 pages`, `2 pages`; the noun must take a plain `s`."""
    return f"{count} {noun}{'' if count == 1 else 's'}"
