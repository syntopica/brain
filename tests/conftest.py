"""Keep the developer's own instance settings out of every test."""

import os

import pytest


@pytest.fixture(autouse=True)
def without_instance_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    """Drop the variables the configuration reads.

    A shell that exports a capture origin made the healthy-instance tests fail,
    because the origin is honoured and its token is not there.
    """
    for name in list(os.environ):
        if name == "SYNTOPICA_DATA" or name.startswith(("CAPTURE_", "CLIPS_")):
            monkeypatch.delenv(name)
