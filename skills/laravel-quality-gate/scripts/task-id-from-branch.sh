#!/usr/bin/env bash
# Print the task ID found in the current (or given) branch name, uppercased.
# Prints nothing (exit 0) when the branch carries no ID.
# Override the pattern with TASK_ID_REGEX (POSIX ERE).
set -euo pipefail

branch="${1:-$(git rev-parse --abbrev-ref HEAD 2>/dev/null || true)}"
# Default assigned separately: a "}" inside ${VAR:-default} would end the expansion early.
regex='[A-Za-z]{2,}-[A-Za-z]?[0-9]+'
[ -n "${TASK_ID_REGEX:-}" ] && regex="$TASK_ID_REGEX"

# Match the ID as a whole token: delimited by start/end or / _ - .
# (a plain match could swallow part of a longer word).
id="$(printf '%s' "$branch" \
  | grep -oE "(^|[/_.])${regex}([/_.-]|$)" \
  | head -n1 \
  | grep -oE "${regex}" \
  | head -n1 || true)"

[ -n "$id" ] && printf '%s\n' "$id" | tr '[:lower:]' '[:upper:]'
exit 0
