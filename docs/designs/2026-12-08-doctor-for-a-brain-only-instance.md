# Design: `doctor` for a brain-only instance

Date: 2026-12-08. Status: proposed. Source: `docs/audits/review-2026-12-08.md`,
findings C1, C2, C3 and C4.

## Problem

The README's quick start is a brain-only instance: one engine, no clips. That
is the layout `doctor` covers least.

1. **The public-remote refusal does not run.** `doctor_checks.py:48-52` calls
   `doctor_archive` only when a clips archive is configured. A brain-only data
   repository whose remote is the public engine passes. For an instance with
   clips the data repository is covered by accident: the archive sits inside
   it, so `git -C <archive>` inspects the enclosing repository.
2. **It is asked for files of features it does not run.** Four paths under
   `.config/` (three newsletter sender lists and the project aliases) are
   `x-path-kind: required` with defaults, so `doctor` fails `paths` until they
   exist. The README warns that `doctor` will name what it expects, so this is
   announced; it is still four files for features the instance has not
   declared.
3. **No test or CI job runs the minimal instance.** The fixture always creates
   the four files, and the CI `instance` job builds from the fixture.
4. **`--skip` accepts every check name**, including `configuration`, which is
   the only check reported when the configuration cannot load. Skipping it
   yields `ok: true` for an instance nothing could read.

## Goals

- The data repository's remotes are checked against the public engine
  identities on every instance.
- A path is required only when the feature that reads it is declared.
- The minimal instance in the README is the one CI runs.
- A skip cannot turn "could not load" into "healthy".

## Design

### The remote check is about the data repository

Rename the check's subject, not its name: `doctor_archive` keeps the `archive`
check name, because pollers store it, and inspects
`config.archive or config.data_root`. When the archive is its own nested
repository both are inspected.

The matcher, `doctor_public_remote`, gains three host forms and the remaining
engine identities:

- hosts `github.com`, `www.github.com` and `ssh.github.com`, with a trailing
  dot removed;
- the identity set is derived from the engines the schema names, not listed by
  hand, so a sixth engine does not need a second edit.

The check stays an identity check. It cannot know whether an arbitrary
repository is public without a network call, and `doctor` makes none. The
docstring and the README should say so in one sentence, so a pass is not read
as "this remote is private".

### A path is required when its feature is declared

`load_syntopica_config.py:52-53` already drops clips paths when no clips engine
is declared, with a comment recording why. Generalise that one rule into a
table in the schema, not in the loader: a new annotation,
`"x-requires-engine": "clips"`, on each path that only an engine other than
brain reads. The loader drops annotated paths whose engine is absent. The
existing `field[0] != "clips"` filter becomes the first user of the annotation.

Which engine reads the newsletter lists and the project aliases is not
derivable from this repository; nothing here reads them. That is the one open
question below, and it decides the annotation's values.

The fallback, if the owning engine cannot be named, is to mark the four paths
`state`: `doctor` then reports them as "not created yet" without failing.

### CI runs the instance the README describes

Add a second step to the `instance` job that writes a configuration by hand,
with only `brain` and `engines.brain`, into an empty directory with `git init`,
and runs `doctor`, `index --check` after `index`, and `graph`. It uses no
fixture, so it fails when the README's instructions stop being enough.

### Skips are for the caller's environment

`doctor_skip_arguments` documents its purpose: a poller that receives no
credentials skips the checks that read that environment. Restrict the accepted
names to those checks, `executables` and `credentials`, and add a top-level
`"skipped": [...]` to the document so a reader can tell a clean pass from a
narrowed one. `schemaVersion` stays 1: the field is additive.

This is a behaviour change for any caller skipping another name. The error
message names the two accepted checks.

## Alternatives considered

- **Run the remote check at load time for every command.** It would refuse
  `index` and `lint` on a misconfigured remote, which protects more, but a
  remote is not a reason to refuse to build an index, and load already costs
  15 to 25 Git processes.
- **Leave skips unrestricted and add only the `skipped` field.** Smaller, and
  it makes the narrowing visible. It still lets `ok: true` describe an instance
  that did not load. Acceptable as a first step if a caller depends on skipping
  `repositories` today.

## Test plan

- A brain-only fixture whose `origin` is a public engine identity fails
  `archive`; the same with a `pushurl`.
- Three rows in `test_public_remote_url_forms` for the new host forms, one per
  added engine identity.
- A brain-only instance with no `.config/` directory passes `doctor`.
- `--skip configuration` is rejected with the accepted names in the message;
  `--skip credentials` yields `"skipped": ["credentials"]`.

## Open questions

- Which engine reads `newsletter.*` and `projects.aliases`. The answer is in
  the sibling engines, not here.
- Whether any deployed poller skips a check other than `executables` or
  `credentials`.
