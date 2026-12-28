# Using brain

The [quick start](../README.md#quick-start) puts the engine in `brain/` and the wiki in `wiki/`. Use that layout for the examples below, except for the alternative hub setup. Run the commands from `wiki/`.

## Choose a wiki

Keep your Markdown, raw sources, captures and any scripts you write in your data repository. The engine has its own Git repository. The two can be siblings, or you can put the engine in an ignored directory inside the wiki.

Every command accepts `--data PATH` before the command name. The examples use `--data .` to select the current directory even if you have another wiki configured. Without that option, brain checks `SYNTOPICA_DATA`. If neither is set, it looks for the nearest `syntopica.config.json` from the working directory up to and including the first Git root. It stops there to avoid picking up a parent wiki.

To set up a wiki by hand, follow the [installation and setup steps](../README.md#install). The [full example](../schema/syntopica.config.example.json) includes several engines. For brain alone, keep `schemaVersion`, `instanceId`, `brain` and `engines.brain`. Set the paths to match your layout. Each engine must have its own Git repository, separate from the data repository.

The [configuration schema](../schema/syntopica-config.schema.json) rejects unknown keys. Track `syntopica.config.json` in Git. For settings that only apply on your machine, put `syntopica.local.json` beside it and add that name to the wiki's `.gitignore`. Local values override tracked ones. Each relative path starts at the file that declares it.

List each directory of pages in `brain.pages`. Brain reads the Markdown files directly inside each one. List a subdirectory separately if it has pages too. Keep captures outside those directories so that searches skip them.

## Alternative setup with the Syntopica hub

The [hub](https://github.com/syntopica/syntopica) creates the configuration, initializes Git and makes the data directories. It ignores `engines/` in the data repository. This route installs the hub with uv and includes the engine's development tools. Make sure uv's tool directory is on your `PATH`. Start in a new empty directory.

```bash
uv tool install git+https://github.com/syntopica/syntopica
mkdir -p wiki/engines && cd wiki
git clone https://github.com/syntopica/brain.git engines/brain
(cd engines/brain && uv sync)
syntopica init --with brain
```

```text
...
Installed 1 executable: syntopica
Cloning into 'engines/brain'...
...
Creating virtual environment at: .venv
...
wrote .../wiki/syntopica.config.json for brain
initialised a Git repository at .../wiki
...
```

Copy the two page examples from the [quick start](../README.md#quick-start) into this wiki. Use the launcher inside `engines/` for this layout.

```console
$ engines/brain/bin/brain --data . index
index.md: 2 pages
$ engines/brain/bin/brain --data . graph
pages 2  links 2  orphans 0  dangling 0  unindexed 0
wrote .../wiki/graph.html
$ engines/brain/bin/brain --data . lint
lint: 2 pages, 0 issues
$ engines/brain/bin/brain --data . doctor
PASS configuration: valid
...
PASS archive: no public engine remote
```

## Maintain the pages

Ask your agent to read the [page format](../SCHEMA.md) before it edits the wiki. Give it the source for a decision, ask it to update the existing page and check the change against the source before you commit. Keep the original in `sources/` or record where to find it.

Write `[[pages/cache]]` for `pages/cache.md` in the example. Page IDs are relative to the directory containing the index and omit `.md`. The short link `[[cache]]` also works if only one page has that filename. When two directories contain `cache.md`, use the full ID.

Rebuild the index after changing summaries. To check a copy without writing, run the following command. It printed nothing and exited 0 on the example. A stale map gives a nonzero exit status.

```bash
../brain/bin/brain --data . index --check
```

The graph counts links from other pages. A link from the index alone leaves a page orphaned. A group can have no orphans and still be disconnected from the rest of the wiki. Brain checks for these groups by following links in either direction. For suggestions, it looks for pages that share a source or a neighbor. Matching page types add to the score, but a type match alone is insufficient.

## Check the setup

```console
$ ../brain/bin/brain --data . doctor
PASS configuration: valid
...
PASS repositories: valid Git identities
PASS retrieval: keyword only (`brain find`); add the atrium engine for semantic search
PASS api: supported
PASS executables: all present
PASS credentials: CAPTURE_TOKEN not required
PASS archive: no public engine remote
```

Doctor names missing paths, checks the Git repositories and engine API versions, and looks for required executables on `PATH`. Brain alone needs neither Clips nor a capture token. With capture enabled, doctor checks whether `CAPTURE_TOKEN` has a value. It cannot tell whether a service accepts the token or a runner is signed in. [Clips](https://github.com/syntopica/clips) handles ingestion and its runners.

Doctor checks local fetch and push URLs for the data repository and any configured Clips archive. It fails if it recognizes a public Syntopica engine as a remote. It compares repository names without asking a server. A pass cannot tell you who has access. Check visibility yourself before pushing wiki files.

Keyword search alone is a supported setup. If you also configure a checkout under `engines.atrium`, doctor reports that configuration. Only [Atrium](https://github.com/syntopica/atrium) can tell you whether it has built a semantic index. A successful setup check does not change how brain searches.

## JSON for scripts

These examples use the two pages in the README. Long output is shortened with `...`. Every document carries `"schemaVersion": 1`. Parse the output itself to check for findings. Lint and doctor in JSON mode exit 0 even when they report problems. The text versions return a nonzero status on failure.

### Lint and setup checks

```console
$ ../brain/bin/brain --data . lint --json
{"schemaVersion": 1, "pageCount": 2, "indexStale": false, "issues": []}
$ ../brain/bin/brain --data . doctor --json
{"schemaVersion": 1, "ok": true, "skipped": [], "checks": [{"name": "configuration", "ok": true, "code": "ok"}, ...
$ ../brain/bin/brain --data . doctor --json --skip credentials --skip executables
{"schemaVersion": 1, "ok": true, "skipped": ["credentials", "executables"], ... {"name": "credentials", "ok": true, "code": "skipped"}, ...
```

Lint gives the page ID and a fixed `code` for each issue. Check `indexStale` separately. An unresolved link from a shared wiki page has code `shared_link_unresolved` and does not fail text lint. Doctor gives each check a `name`, `ok` and `code`. Both omit the human messages and page bodies.

For a monitor that runs without credentials, put `--skip credentials` after `--json`. You can repeat `--skip` for `executables`. These are the only two checks you can mark as skipped. Doctor does not run a skipped check; it reports it as passing with code `skipped`. Read the `skipped` list before treating a pass as complete.

### Graph and link suggestions

```console
$ ../brain/bin/brain --data . graph --json --no-html
{"schemaVersion": 1, "nodes": [{"id": "pages/cache", "type": "concept", "degree": 2}, ... "edges": [{"source": "pages/cache", "target": "pages/releases"}, ... "orphans": [], "dangling": []}
$ ../brain/bin/brain --data . graph --json --related --limit 3
{"schemaVersion": 1, "total": 0, "pairs": []}
```

Neither command writes a file. The graph includes page IDs, types, link counts, edges, orphans and dangling links. It omits titles and bodies. The second command requests up to three pairs in order of score. These two pages already link to each other, so there is nothing to suggest.

### Page text and search results

```console
$ ../brain/bin/brain --data . page --json --id pages/cache
{"schemaVersion": 1, "id": "pages/cache", "frontmatter": {"title": "Browser cache", ... "truncated": false, "links": {"outbound": [{"target": "pages/releases", "exists": true}], "inbound": ["pages/releases"]}}
$ ../brain/bin/brain --data . find --json browsers
{"schemaVersion": 1, "query": "browsers", "hits": [{"page": "pages/cache.md", "title": "Browser cache", "heading": "## Cached files", "line": 10, "text": "Browsers can request old scripts for a week. See [[pages/releases]]."}]}
```

The page reader returns the fields at the top of the file, the body and its links. It limits the body to 1 MiB and sets `truncated` if it cuts the text. It refuses IDs outside the configured page directories. An invalid or missing page returns an error document and exits 1. Search hits include the filename extension, which you must remove to request the page by ID. Both commands can put page content in logs.

## Measure search quality

The [evaluation scripts](../tools/eval) use the same keyword ranking as search. They also try personalized PageRank, which starts with the keyword hits and follows links. Recall at five measures how many of the expected pages appear in the first five results for each question. The script prints the mean for each method. It does not grade the answers.

Use Python 3.12 or newer. From the standalone example wiki, make a small question set and point the script at it.

```bash
cat > queries.toml <<'TOML'
[[query]]
question = "Why do browsers request old scripts?"
expected_pages = ["pages/cache"]

[[query]]
question = "How many days do we keep a build?"
expected_pages = ["pages/releases"]
TOML
SYNTOPICA_EVAL_QUERIES=queries.toml python3 ../brain/tools/eval/run.py --data .
```

```text
2 questions, recall@5
  keyword: 1.00
  pagerank: 1.00
```

Two pages fit inside five results. Use the example to check the setup. To judge a change to your wiki, write your own questions before you change the pages, then compare the scores. Include questions with no answer by setting `expected_pages = []`. The [sample questions](../tools/eval/queries.toml) show the format and refer to pages outside this repository.
