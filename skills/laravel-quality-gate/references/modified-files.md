# Modified files

Run from anywhere inside the repo:

```bash
scripts/changed-files.sh        # path relative to the skill directory
```

It prints, one per line and repo-relative:
- tracked files changed vs `HEAD` (staged + unstaged, diff filter `ACMR`)
- untracked files not ignored by `.gitignore`
- only `*.php`; deleted files are excluded

Behavior notes:
- Empty output means there is nothing to check: stop, do not fall back to the whole project.
- Files under `vendor/`, `storage/` or `bootstrap/cache/` are normally gitignored; if one still appears, drop it from the list and tell the user.
- Blade templates (`*.blade.php`) match the filter. Pint formats them only if the project configures it; Larastan ignores them. Keep them in the Pint list and exclude them from the Larastan list.
- Files under `tests/` are analyzed by Sonar with `scope: TEST`, everything else `MAIN`.
- Keep the same list for every step so re-verification is comparable.
