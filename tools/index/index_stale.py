"""Whether the configured index no longer matches the pages it lists."""

from pathlib import Path

from tools.index.normalized import normalized
from tools.index.read_page_text import read_page_text
from tools.index.rendered import rendered
from tools.index.syntopica_config import SyntopicaConfig


def index_stale(config: SyntopicaConfig, directories: tuple[Path, ...]) -> bool:
    """True when the index is absent, unreadable or differs from a fresh render."""
    current = read_page_text(config.index)
    return current is None or normalized(current) != normalized(
        rendered(config.index.parent, directories, config.inbox, config.index)
    )
