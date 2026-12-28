"""Help for the commands `brain` parses itself; the others print their own."""

COMMAND_HELP = {
    "lint": (
        "usage: brain lint [--json]\n\n"
        "Check the wiki's index, links and page fields without writing anything."
    ),
    "doctor": (
        "usage: brain doctor [--json [--skip NAME]...]\n\n"
        "Check the configuration. --skip does not run that check; "
        "NAME is credentials or executables."
    ),
    "page": "usage: brain page --json --id ID\n\nPrint one page as a document.",
}
