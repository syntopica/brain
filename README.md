<p align="center"><img src="https://raw.githubusercontent.com/syntopica/brain/main/docs/images/hero.png" width="100%" alt="brain: a white robot takes scattered notes and chat messages and files them as pages of a tidy, linked wiki"></p>

# brain

**Keep your personal wiki in Git as plain Markdown that your AI agent can search and update across sessions.**

[![Quality on main](https://github.com/syntopica/brain/actions/workflows/quality.yml/badge.svg?branch=main)](https://github.com/syntopica/brain/actions/workflows/quality.yml)
[![MIT license](https://img.shields.io/badge/license-MIT-blue.svg)](https://github.com/syntopica/brain/blob/main/LICENSE)
[![Python 3.12+](https://img.shields.io/badge/python-3.12%2B-blue.svg)](https://github.com/syntopica/brain/blob/main/pyproject.toml)

You ask why you keep old builds for seven days. Your agent reads the release notes and digs through a chat about broken pages. Next session, it has to find the same evidence all over again.

Ask your agent to write the decision once and link it to the reason. Brain builds an index and a link graph from those pages. In the next session, you or your agent can search for the exact line. In this [LLM Wiki](https://github.com/syntopica/brain/blob/main/SCHEMA.md) approach, you choose the agent and review its edits in Git.

<p align="center"><img src="https://raw.githubusercontent.com/syntopica/brain/main/docs/images/how-it-works.png" width="100%" alt="How it works in four steps: source, write, link, check"></p>

## Install

You need Git, Python 3.12 or newer and [uv](https://docs.astral.sh/uv/). Start in an empty directory in a Bash or zsh shell. You run brain from its checkout.

```bash
git clone https://github.com/syntopica/brain.git
uv sync --project brain --locked --no-default-groups
```

```text
Cloning into 'brain'...
...
Creating virtual environment at: brain/.venv
...
 + syntopica-brain==0.1.0 (from ...)
```

## Quick start

Create a separate Git repository for your wiki. The configuration points back to the engine you installed.

```bash
mkdir wiki && cd wiki
git init --quiet
mkdir pages sources ledger
cat > syntopica.config.json <<'JSON'
{
  "schemaVersion": 1,
  "instanceId": "demo",
  "brain": {"pages": ["pages"], "sources": "sources", "index": "index.md", "ledger": "ledger"},
  "engines": {"brain": {"path": "../brain", "apiVersion": 1}}
}
JSON
```

Write two pages by hand to try it without an agent. The `summary` goes into the index. Each `[[link]]` points to another page.

```bash
cat > pages/releases.md <<'PAGE'
---
title: Releases
type: concept
updated: 2026-01-15
summary: 'How long to keep a release.'
---

Keep the last build for seven days. See [[pages/cache]].
PAGE
cat > pages/cache.md <<'PAGE'
---
title: Browser cache
type: concept
updated: 2026-01-15
summary: 'Why old scripts must stay online.'
---

## Cached files

Browsers can request old scripts for a week. See [[pages/releases]].
PAGE
```

Build the index and list its page links. Then look up the reason for the seven-day rule.

```console
$ ../brain/bin/brain --data . index
index.md: 2 pages
$ grep -o '\[\[.*\]\]' index.md
[[pages/cache]]
[[pages/releases]]
$ ../brain/bin/brain --data . find browsers
pages/cache.md:10  Browser cache
    ## Cached files
    Browsers can request old scripts for a week. See [[pages/releases]].
```

Build the link graph and check the pages.

```console
$ ../brain/bin/brain --data . graph
pages 2  links 2  orphans 0  dangling 0  unindexed 0
wrote .../wiki/graph.html
$ ../brain/bin/brain --data . lint
lint: 2 pages, 0 issues
```

Open `graph.html` in your browser. It shows the two pages linked to each other. No server is needed. Open `index.md` in your editor to read their summaries. To change one, edit the page and rebuild the index. You choose when to commit the files in `wiki/`.

## What you get

- **A map of your wiki.** The index groups pages by directory. If a page directory disappears, brain refuses to replace the index with a shorter one.
- **A line you can check.** Search ranks pages by their words and shows the file, line number and section heading when available. It skips captures stored outside your page directories.
- **Missing connections.** The graph reports broken links, isolated groups and pages with no incoming links. It suggests pairs to connect based on shared sources, neighbors and page types.
- **Checks before you commit.** Lint flags bad filenames, missing page fields, broken links and an outdated index. A page with no incoming links appears in the graph and can still pass lint.
- **Results for scripts.** Read one page with its incoming and outgoing links, or get search results, graph data and checks as [JSON](https://github.com/syntopica/brain/blob/main/docs/using-brain.md#json-for-scripts).

## Status and limits

Brain is an early command-line tool ([version 0.1.0](https://github.com/syntopica/brain/blob/main/pyproject.toml)). [CI](https://github.com/syntopica/brain/blob/main/.github/workflows/quality.yml) runs on Ubuntu with Python 3.12 and 3.13. The quick start also ran on macOS. CI does not cover macOS or Windows.

**There are no embeddings in brain.** Search can miss a paraphrase or a question in another language. Use Atrium if you need semantic search. If you only need to search raw files, use your editor's folder search.

You or your agent must write and update the pages. Brain has no built-in writer, chat interface or fact checker.

## Privacy and safety

Installation downloads code. Once installed, brain reads your local configuration, Git metadata and wiki files. Brain writes the index and a self-contained HTML graph. It works offline and calls no model.

Keep the wiki repository private. The graph includes page titles and links. Search results can quote page text. Check what your own agent sends to its provider before giving it access.

## Where it fits in Syntopica

Brain works alone. The [Syntopica hub](https://github.com/syntopica/syntopica) can create the wiki layout, and [Clips](https://github.com/syntopica/clips) can turn saved articles into pages. [Atrium](https://github.com/syntopica/atrium) can index the pages alongside agent conversations and search both.

## Documentation

| Guide | What it covers |
| --- | --- |
| [Using brain](https://github.com/syntopica/brain/blob/main/docs/using-brain.md) | Hub setup, selecting a wiki, setup checks and JSON examples |
| [Page format](https://github.com/syntopica/brain/blob/main/SCHEMA.md) | Summaries, links, citations and how to record a changed decision |
| [Configuration schema](https://github.com/syntopica/brain/blob/main/schema/syntopica-config.schema.json) and [example](https://github.com/syntopica/brain/blob/main/schema/syntopica.config.example.json) | Allowed settings and a configuration with several engines |
| [Retrieval evaluation](https://github.com/syntopica/brain/blob/main/docs/using-brain.md#measure-search-quality) | Check whether search finds the pages you expect |

## Contributing

Read the [contribution guide](https://github.com/syntopica/.github/blob/main/CONTRIBUTING.md) and the [engine development notes](https://github.com/syntopica/brain/blob/main/CLAUDE.md). [Report bugs](https://github.com/syntopica/brain/issues) with a small example made from invented data. For security issues, follow the [security policy](https://github.com/syntopica/.github/blob/main/SECURITY.md) and use the [private report form](https://github.com/syntopica/brain/security/advisories/new).

## License

[MIT](https://github.com/syntopica/brain/blob/main/LICENSE)
