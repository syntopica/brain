# Design: an instance-data guard that runs without a private pattern file

Date: 2026-12-08. Status: proposed. Source: `docs/audits/review-2026-12-08.md`,
findings A1, A2 and A3.

## Problem

The rule this repository exists to keep is "no instance data in the engine".
Its only enforcement is `tests/test_no_personal_identifier_in_engine.py`, which
scans the tracked tree against a pattern file named by
`SYNTOPICA_PERSONAL_DATA_PATTERNS` and skips when the variable is unset
(`tests/test_no_personal_identifier_in_engine.py:36-38`).

That skip is deliberate, and correct for a contributor. The consequence is that
the guard runs nowhere the repository can see:

- `.github/workflows/quality.yml` sets no `env:` for it, so both matrix legs of
  the `gate` job skip it on every run.
- `lefthook.yml` pre-commit runs gitleaks, ruff and `codeality-py affected`; a
  commit that touches only `todo/**`, `docs/**` or Markdown runs gitleaks alone.
- `lefthook.yml` pre-push runs `codeality-py gate`, which runs the guard only if
  the pushing shell happens to export the variable. Nothing fails when it does
  not.
- `CLAUDE.md` says "a release still checks", but the repository contains no
  release step.

The audit found the result: three closed backlog files under `todo/closed/`
carry a private organisation name, a client project page id and a machine
nickname, and they are on `origin/main`. The guard does scan `todo/`; it would
have caught them had it run. A second class is invisible to it by construction:
commit messages and trailers. Two commits on `main` carry an assistant
co-author trailer and a session URL, one day after a history rewrite removed
exactly that.

## Goals

1. Something fails, in CI and on push, when instance data of a recognisable
   shape enters the tracked tree, with no private input.
2. The private pattern scan stops being optional at the one place where it can
   run: the owner's push.
3. Commit messages are covered, not only file contents.
4. A contributor without the pattern file can still run the whole suite.

## Non-goals

- Putting the pattern file, or a hash of it, in the repository or in a CI
  secret. The patterns are themselves instance data; a secret readable by a
  fork's workflow run or echoed by a failing `rg -f` is a leak with extra steps.
- Rewriting the history that already carries the values. That is an owner
  decision recorded separately in the backlog.

## Design

Three layers, each closing a gap the others cannot.

### Layer 1: a structural scan with no private input (always on)

A new test, `tests/test_no_instance_shaped_value_in_engine.py`, walks
`git ls-files` in Python and fails on shapes that are instance data whatever the
instance is:

- home paths: `/Users/<name>/`, `/home/<name>/`, a leading `~/` followed by a
  path segment;
- email addresses, other than an allowlisted set of documentation domains
  (`example.test`, `example.com`, `example.org`) and `noreply` forms;
- secret references and private endpoints: `op://`, RFC 1918 addresses,
  `*.local` and `*.internal` hostnames;
- `owner/repository` GitHub identities whose owner is not in a tracked
  allowlist. The allowlist is public by nature: the engine's own organisation
  and the upstream projects it names.

The regular expression already exists for the fixture
(`tests/test_make_data_directory.py:76`); this test applies the same idea to the
whole tracked tree. It reads files in Python for the reason that test's
docstring gives: a missing `rg` should not turn a scan into a
`FileNotFoundError`.

The allowlist is a tracked file, `tests/instance_shape_allowlist.toml`, with one
entry per exemption and a required `reason`. An exemption without a reason
fails the test. This is the same "prefer a role to a suppression" rule the
repository applies to `codeality-py`.

This layer would have caught the organisation identity and the wrapper path in
the backlog files. It would not have caught the client project page id or the
machine nickname, which are ordinary words. Layer 2 exists for those.

### Layer 2: the private scan is required where it can run

- In `lefthook.yml` pre-push, add a command before the gate that fails with a
  one-line message when `SYNTOPICA_PERSONAL_DATA_PATTERNS` is unset or names a
  missing file, unless `SYNTOPICA_GUARD_WAIVED=1` is set. A contributor without
  patterns sets the waiver once; the owner never does. The waiver is an explicit
  act with a name, which a silent skip is not.
- In the guard test, treat an empty pattern file and a blank pattern line as
  errors. A blank line matches every file today, which fails loudly, but an
  empty file passes vacuously.
- Make `tests/test_make_data_directory.py:55` and the guard agree on "unset":
  one uses `is None`, the other `not patterns`.

### Layer 3: commit messages

- Add a `commit-msg` hook to `lefthook.yml` that rejects assistant co-author
  trailers and session URLs. It is a three-line shell check and needs no
  patterns.
- Extend the private scan to `git log --format='%an%n%ae%n%B' origin/main..HEAD`
  so a private name in a commit message fails before the push, and add the same
  structural shapes from layer 1 to that range.

### What changes in CI

Only layer 1 and the commit-message shape check run in CI, over
`github.event.before..github.sha` for pushes and the pull request range for
pull requests. No secret is added.

## Alternatives considered

- **Fail CI when the variable is unset.** Rejected: CI can never hold the
  patterns, so the job would be permanently red or permanently waived.
- **A CI secret holding the patterns.** Rejected under non-goals. Pull requests
  from forks would not receive it anyway, which is where an outside contribution
  arrives.
- **gitleaks custom rules.** gitleaks is already wired at commit, push and CI.
  Custom rules could express layer 1, but its allowlist has no required reason
  and its rule file would be a second place to maintain shapes. Worth revisiting
  if the Python test grows.

## Test plan

- A temporary Git repository with one tracked file per shape; each must fail
  with the file named. One file per allowlisted form; each must pass.
- An allowlist entry without `reason` fails.
- A commit message carrying a co-author trailer is rejected by the hook script,
  run directly on a message file.
- An empty pattern file fails the private guard.

## Rollout

1. Land layer 1 with the allowlist entries the current tree needs. Expect it to
   fail on the three closed backlog files until their notes are reworded; that
   failure is the point.
2. Land the commit-msg hook.
3. Land the pre-push requirement last, after the owner's shell exports the
   variable, so the first push does not block on it.

## Open questions

- Whether the documentation-domain allowlist should include the engine's own
  public URLs or whether those belong only in `pyproject.toml`.
- Whether `todo/` should keep free-text notes at all in a public repository, or
  whether notes that describe an instance belong in the instance's backlog with
  only a neutral title here.
