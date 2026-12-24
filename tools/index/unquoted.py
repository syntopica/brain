"""Remove the YAML quoting around one scalar."""

_PAIR = len("''")


def unquoted(value: str) -> str:
    """The value without its surrounding quotes, a doubled `''` collapsed.

    One matching pair only: stripping every quote character from both ends cut
    the last word of a title that itself ends in a quotation.
    """
    if len(value) < _PAIR or value[0] != value[-1]:
        return value
    if value[0] == "'":
        return value[1:-1].replace("''", "'")
    if value[0] == '"':
        return value[1:-1]
    return value
