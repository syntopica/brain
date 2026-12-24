"""Say what is wrong with a question set before any of it is scored."""


def question_set_error(queries: object) -> str | None:
    """The first defect of the `[[query]]` tables, or None when all are usable.

    Checked whole and up front: an entry without a field used to raise in the
    middle of the report, after the scores of the questions before it.
    """
    if not isinstance(queries, list) or not all(isinstance(query, dict) for query in queries):
        return "must list its questions as [[query]] tables"
    if not queries:
        return "holds no [[query]]"
    for number, query in enumerate(queries, start=1):
        if not isinstance(query.get("question"), str) or not query["question"].strip():
            return f"has no `question` text in [[query]] number {number}"
        pages = query.get("expected_pages")
        if not isinstance(pages, list) or not all(isinstance(page, str) for page in pages):
            return f"has no `expected_pages` list of page ids in [[query]] number {number}"
    return None
