#!/usr/bin/env bash
# A lefthook script, not a command: lefthook skips every command on a push that
# only deletes, renames or moves files, and the gate with the two guards is one.
set -euo pipefail
bash .lefthook/require-private-patterns.sh
exec uv run pytest -q \
  tests/test_no_instance_shaped_value_in_engine.py \
  tests/test_no_personal_identifier_in_engine.py
