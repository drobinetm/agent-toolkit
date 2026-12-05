# Pint and Larastan

Run from the repo root, on the modified-file list only.

## PHP runtime (the "runner")
All commands below start with `php ...`. If preflight says `php=missing`, the host cannot run them. Do not assume a runtime:
1. Check the project docs (`README`, `docs/`) and files like `docker-compose*`, `Makefile`, `vendor/bin/sail` for the project's own way to run PHP.
2. Otherwise ask the user how to run PHP (container image, Sail, other). If they choose a container, mount the project and run as the host user, e.g. `podman run --rm --userns=keep-id -v "$PWD:/app" -w /app <image> php ...` (adapt to docker/image). Confirm the image first.
3. Use one runner for every step and mention it in the report.
Also read the project's own static-analysis docs when present: they may define commands, a baseline or hooks (lint-staged, git hooks) that must be respected.

## Pint (style)
```bash
php <pint_bin> --test -v <files>   # check only; exit 1 = style violations, shows the diff
php <pint_bin> <files>             # apply fixes (ONLY after user confirmation)
```
`<pint_bin>` is the `pint_bin=` value from `scripts/preflight.sh` (not necessarily `vendor/bin/pint`).
- If Pint was not detected -> follow the ask-then-explain flow in `references/preflight.md`.
- A `pint.json` in the root is honored automatically; do not override the preset.
- After applying, show `git diff --stat` for the touched files.

## Larastan (static analysis)
```bash
php <phpstan_bin> analyse --no-progress --error-format=raw <php-files-without-blade>
```
`<phpstan_bin>` is the `phpstan_bin=` value from `scripts/preflight.sh` (e.g. `vendor/bin/phpstan` or `tools/phpstan/vendor/bin/phpstan`); never hardcode it.
- Config/setup error instead of analysis results (e.g. `File '...extension.neon' is missing or is not readable`): Larastan did NOT run. Report it as `failed to run (setup)`, not as a pass or as code errors. Find the cause read-only (declared in the tools project's `composer.json`/lock but absent from its `vendor/`?) and propose the project's documented install command (e.g. `composer install --working-dir=tools/phpstan`). Ask before running it.
- A project baseline (`phpstan-baseline*.neon`) is part of the config: errors it covers are expected; never regenerate it unless the user asks.
- Needs a `phpstan.neon`/`phpstan.neon.dist` including `larastan/larastan` extension. If no config exists, report it and ask the user before creating one; do not invent a level.
- Exit 0 = clean. Exit 1 = errors; each raw line is `file:line:message`.
- Fix flow: group errors by file, propose a concrete change per error (typehint, null check, PHPDoc generic...), ask confirmation, apply, re-run. Maximum 2 rounds; remaining errors are reported, not hidden.
- Never "fix" by adding to `ignoreErrors` or a baseline unless the user asks for it.
- Analyzing a subset can miss errors that need cross-file context; mention this limit in the summary.

## Order
Pint first (style changes can shift line numbers), then Larastan.
