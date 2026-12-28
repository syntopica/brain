"""Check the selected wiki's index and links without writing derived files."""

from tools.graph.scan_pages import scan_pages
from tools.index.counted import counted
from tools.index.index_stale import index_stale
from tools.index.ordered_page_directories import ordered_page_directories
from tools.index.page_convention_issues import page_convention_issues
from tools.index.shared_page import shared_page
from tools.index.syntopica_config import SyntopicaConfig


def brain_lint(config: SyntopicaConfig) -> int:
    """Report stale index, dangling links and schema breaches as failures.

    A link left unresolved by a page of a shared brain is listed but does not
    fail: it usually names a private page of whoever wrote it, and this
    instance cannot fix it without editing another team's repository.
    """
    root = config.index.parent
    directories = ordered_page_directories(config.pages)
    pages = scan_pages(root, directories, config.index)
    unresolved = [
        (page, target)
        for page in pages.values()
        for target in set(page["targets"])
        if target not in pages
    ]
    shared = sorted(
        f"unresolved in shared brain: {page['id']} -> [[{target}]]"
        for page, target in unresolved
        if shared_page(root, page, config.shared)
    )
    issues = sorted(
        [
            f"dangling: {page['id']} -> [[{target}]]"
            for page, target in unresolved
            if not shared_page(root, page, config.shared)
        ]
        + [message for _, _, message in page_convention_issues(root, directories, config.index)]
    )
    if index_stale(config, directories):
        issues.append("index is out of date; run brain index")
    for line in issues + shared:
        print(line)
    tail = f", {len(shared)} unresolved in shared pages" if shared else ""
    print(f"lint: {counted(len(pages), 'page')}, {counted(len(issues), 'issue')}{tail}")
    return int(bool(issues))
