#!/usr/bin/env bash
# Refuse a commit message that credits an assistant or links to its session.
# Both name an account rather than the change, and a pushed message is permanent.
set -euo pipefail
if grep -nEi \
  -e '^[[:space:]]*co-authored-by:.*(anthropic|claude|codex|openai|copilot|cursor|gemini)' \
  -e '^[[:space:]]*claude-session:' \
  -e 'https?://(www\.)?(claude\.ai|chatgpt\.com)/(code|codex|share|chat|c)/' \
  -e 'generated (with|by) \[?(claude|codex|chatgpt|copilot|cursor|gemini)' \
  "$1"; then
  echo "commit-msg: remove the assistant trailer or session link shown above" >&2
  exit 1
fi
