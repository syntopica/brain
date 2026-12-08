# Design: one page reader and one link extractor

Date: 2026-12-08. Status: proposed. Source: `docs/audits/review-2026-12-08.md`,
findings D1, D2, D5, D8, E2 and E4.

## Problem

Six findings in the audit are one defect seen from six places: a page is read
and its links extracted by four separate implementations that have drifted.

| Reader | Lists pages | Decodes | Frontmatter end | Link pattern | Bare names |
| --- | --- | --- | --- | --- | --- |
| `tools/graph/scan_pages.py` | `glob("*.md")` | strict UTF-8 | only if the page starts with `---` | closed `[[...]]` | resolved |
| `tools/eval/load_pages.py` | `glob("*.md")` | strict UTF-8 | always, so a horizontal rule cuts the body | no closing `]]` needed | dropped |
| `tools/graph/build.py` (index check) | the index only | strict UTF-8 | n/a | no closing `]]` needed | dropped |
| `tools/index/summary_of.py`, `page_convention_issues.py` | `glob("*.md")` | strict UTF-8 | own copy | n/a | n/a |
| `tools/index/page_document.py` | `page_path` (regular file, contained) | `errors="replace"` | own copy | n/a | n/a |

Each fix so far landed in one reader. `de6b15e` required a closed link in
`scan_pages` and left the other two patterns open. `4bfd0e6` taught the index
about block scalars and `83c7c5c` about folded ones; `load_pages` still returns
`>-` as a summary. `page_path` refuses a symlink that leaves the instance;
`rendered` and `scan_pages` follow it.

The shared pattern itself is wrong in ways no reader handles: an unclosed `[[`
swallows the next link, the table form `[[page\|alias]]` yields a target ending
in a backslash, and code is removed by a single expression that pairs backticks
across paragraphs and ignores `~~~` fences.

## Goals

1. One function lists the pages of a directory; one reads a page; one extracts
   its links. Every command uses them.
2. A page that cannot be read is a lint issue with a code, not a traceback.
3. `lint`, `graph`, `find`, `eval` and `index` agree on what a page's links,
   title and summary are.

## Non-goals

- A Markdown parser. The engine has no runtime dependency
  (`pyproject.toml` lists none) and this design keeps it that way.
- Changing page ids, the index format or the JSON documents.

## Design

Following the repository's file rule, each unit below is its own module under
`tools/index/`, which `tools/graph/` and `tools/eval/` already import from.

### `page_files(directory) -> tuple[Path, ...]`

Sorted `*.md` entries that are regular files and whose resolved path is inside
the resolved directory. This is the containment check `page_path.py:25` already
applies, moved to where every caller gets it. A directory named `x.md`, a
dangling link and a link out of the instance are skipped.

### `page_text(path) -> str | None`

Reads with `encoding="utf-8-sig"`, so a byte-order mark is dropped once. Returns
`None` on `UnicodeDecodeError` or `OSError`. Callers that build output skip the
page; `page_convention_issues` reports it as `page_unreadable`. `brain page`
keeps its lossy read, because it serves one requested page and a replacement
character is better than nothing there.

### `split_frontmatter(text) -> tuple[str, str]`

Returns `(block, body)`. The block is non-empty only when the first line is
`---` and a closing fence exists; otherwise the whole text is body. This is the
rule `scan_pages` has and `load_pages` and `matching_section` lack.

### `unquoted(value) -> str`

The unquoting `summary_of.py:22-25` already does correctly: strip one matching
pair of quotes and collapse a doubled single quote. Used for title, type,
updated, summary and sources in place of `.strip("'\"")`.

### `link_targets(body) -> list[str]`

Two passes, both line-oriented:

1. Drop fenced blocks: a line opening with three or more backticks or tildes
   starts a fence that ends at a line with the same marker of at least the same
   length.
2. On each remaining line, drop inline spans (`` `[^`\n]*` ``), then match

   ```python
   LINK = re.compile(r"\[\[([^\[\]|#\\\n]+)\\?(?:[|#][^\[\]\n]*)?\]\]")
   ```

The target excludes `[`, so an unclosed `[[` cannot absorb the next link;
excludes the backslash and allows one before the separator, so the table form
resolves to the page; and excludes the newline, so a link cannot span lines.

Bare-name resolution stays in `scan_pages`, which is the only caller that has
every page. `load_pages` gets its edges from `scan_pages` output instead of
re-deriving them, which closes the gap where bare links are edges for `lint`
and not for PageRank.

### What each caller becomes

- `scan_pages`: `page_files`, `page_text`, `split_frontmatter`,
  `link_targets`.
- `load_pages`: the same, plus `folded_value` for title and summary.
- `graph/build.py` index check: `link_targets` over the index, with bare names
  resolved through the same table.
- `rendered`, `summary_of`, `page_convention_issues`: `page_files` and
  `page_text`.
- `find/matching_section`: `split_frontmatter` to decide what is frontmatter.

## Behaviour changes to expect

- The eval baseline moves. `tests/test_eval_baselines.py:163-177` pins the
  horizontal-rule cut as "a bug" and must flip; recall numbers recorded against
  a real instance will shift slightly because bare links become edges. Record
  the new baseline in the same change.
- Lint on an existing instance may report new dangling links, those previously
  hidden inside a mis-paired backtick span, and stop reporting false ones from
  tables. Run it once before and after and keep both outputs in the commit
  message.
- The index is unchanged for well-formed pages. A page with a byte-order mark
  gains its summary.

## Alternatives considered

- **Patch the pattern in each reader.** That is how the readers drifted.
- **A Markdown library.** Correct for fences and spans, but it is the engine's
  first runtime dependency, for two regular expressions' worth of behaviour.
- **Strip code with one multi-line expression.** A single expression cannot
  honour the rule that a fence closes with a marker at least as long as its
  opener, and the current one-expression approach is the defect.

## Test plan

One table-driven test for `link_targets`, one row per case: unclosed `[[`
before a real link; `\|` in a table, qualified and bare; `~~~` fence; four
backtick fence containing three; stray backtick before a link in a later
paragraph; `[[a#h]]`; `[[a|b]]`; a link split across lines. One test each for
`page_files` (directory named `x.md`, dangling link, link out of the instance)
and `page_text` (byte-order mark, Latin-1). One agreement test: for a fixture
instance, the edge set `eval` scores equals the edge set `scan_pages` returns.

## Order of work

1. `link_targets` with its test, adopted by `scan_pages` only. This is the
   change that affects lint results.
2. `page_files` and `page_text`, adopted by the index and lint readers.
3. `split_frontmatter` and `unquoted`, adopted everywhere.
4. `load_pages` and the index check move last, with the baseline update.
