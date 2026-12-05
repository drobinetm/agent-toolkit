#!/usr/bin/env bash
# Print modified, staged and untracked PHP files (one per line, repo-relative).
# Deleted files are excluded. Never lists unchanged files.
set -euo pipefail

root="$(git rev-parse --show-toplevel)"
cd "$root"

{
  # Modified/added/copied/renamed vs HEAD (covers staged + unstaged).
  if git rev-parse --verify -q HEAD >/dev/null; then
    git diff --name-only --diff-filter=ACMR HEAD
  else
    git diff --name-only --cached --diff-filter=ACMR
  fi
  # Untracked, respecting .gitignore.
  git ls-files --others --exclude-standard
} | grep -E '\.php$' | sort -u | while IFS= read -r f; do
  [ -f "$f" ] && printf '%s\n' "$f"
done || true
