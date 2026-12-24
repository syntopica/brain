"""Prevent authenticated remote URLs from entering configuration state."""

from __future__ import annotations

import re
from typing import cast

from tools.index.invalid_syntopica_config_error import InvalidSyntopicaConfigError
from tools.index.validate_syntopica_url import validate_syntopica_url


def validate_syntopica_urls(value: object) -> None:
    """Check every configured string, telling a URL from prose that quotes one.

    A setting such as `newsletter.triageProfile` is free text: a question mark
    after a link there is punctuation, not a signed query. Text of more than one
    word is therefore refused only for a login inside a URL, which is a secret
    wherever it is written.
    """
    if isinstance(value, dict):
        for child in cast(dict[str, object], value).values():
            validate_syntopica_urls(child)
    elif isinstance(value, list):
        for child in cast(list[object], value):
            validate_syntopica_urls(child)
    elif isinstance(value, str):
        if len(value.split()) == 1:
            validate_syntopica_url(value.strip())
        elif re.search(r"://(?!git@)[^\s/?#@]*@", value):
            raise InvalidSyntopicaConfigError("Configuration text contains a URL with credentials")
