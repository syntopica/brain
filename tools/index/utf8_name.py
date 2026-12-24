"""Whether a file name can be written as UTF-8 text."""


def utf8_name(name: str) -> bool:
    """False for a name holding bytes that are not UTF-8.

    Python carries those bytes as lone surrogates, which raise only when the
    name is printed or written: after the page was read, and once after the
    index had been opened for writing, which left it empty.
    """
    try:
        name.encode("utf-8")
    except UnicodeEncodeError:
        return False
    return True
