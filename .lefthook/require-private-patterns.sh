#!/usr/bin/env bash
# The private scan skips where it has no patterns, which is right for a
# contributor and wrong for whoever holds them: a push went out unscanned once,
# and nothing said so. Skipping is now something you say.
set -euo pipefail
if [ "${SYNTOPICA_GUARD_WAIVED:-}" = 1 ]; then
  echo "pre-push: private-data scan waived by SYNTOPICA_GUARD_WAIVED=1" >&2
elif [ ! -s "${SYNTOPICA_PERSONAL_DATA_PATTERNS:-}" ]; then
  echo "pre-push: set SYNTOPICA_PERSONAL_DATA_PATTERNS to a non-empty pattern file," >&2
  echo "or SYNTOPICA_GUARD_WAIVED=1 if you have no private patterns to scan for" >&2
  exit 1
fi
