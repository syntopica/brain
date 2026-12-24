"""Report pages that break the conventions SCHEMA.md documents."""

import os
import re
from pathlib import Path

from tools.graph.parse_frontmatter import parse_frontmatter
from tools.index.misnamed_pages import misnamed_pages
from tools.index.missing_page_directories import missing_page_directories
from tools.index.page_files import page_files
from tools.index.read_page_text import read_page_text
from tools.index.split_frontmatter import split_frontmatter
from tools.index.summary_of import summary_of

KEBAB_CASE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
REQUIRED_FIELDS = ("title", "type", "updated")


def page_convention_issues(
    root: Path, directories: tuple[Path, ...], index: Path | None = None
) -> list[tuple[str, str, str]]:
    """Name every page whose filename or frontmatter the schema rejects.

    Each issue is `(page id, fixed code, message)`: the code is what a machine
    reader stores, the message what a person reads.

    Lint used to check only the index and its links, while the README, the
    schema and the packaged skill all promised filenames, frontmatter and
    summaries were checked; a stranger reading `0 issues` read it as the whole
    schema having passed.
    """
    issues: list[tuple[str, str, str]] = [
        (section, "page_directory_missing", f"missing: page directory {section} does not exist")
        for section in missing_page_directories(root, directories)
    ]
    for directory in directories:
        # The id the scan uses, so both name a page of a `.` directory alike.
        section = Path(os.path.relpath(directory, root)).as_posix()
        for name in misnamed_pages(directory):
            page = f"{section}/{name}"
            issues.append((page, "filename_not_utf8", f"filename: {page} is not UTF-8"))
        for path in page_files(directory, index):
            page = f"{section}/{path.stem}"
            if not KEBAB_CASE.match(path.stem):
                issues.append(
                    (page, "filename_not_kebab_case", f"filename: {page} is not kebab-case")
                )
            text = read_page_text(path)
            if text is None:
                issues.append(
                    (page, "page_unreadable", f"unreadable: {page} is not a readable UTF-8 file")
                )
                continue
            if split_frontmatter(text)[1] == text:
                issues.append(
                    (
                        page,
                        "frontmatter_unclosed",
                        f"frontmatter: {page} has no closed frontmatter block",
                    )
                )
                continue
            fields = parse_frontmatter(text)
            missing = [field for field in REQUIRED_FIELDS if not fields.get(field)]
            if not summary_of(path):
                missing.append("summary")
            if missing:
                # Absent or empty. A value a formatter wrapped onto indented
                # lines is joined by the reader, so it is not reported.
                issues.append(
                    (
                        page,
                        "frontmatter_incomplete",
                        f"frontmatter: {page} has no {', '.join(sorted(missing))}",
                    )
                )
    return issues
