# Preflight

Run `scripts/preflight.sh` from inside the project before anything else. It prints `key=value` lines and always exits 0; you decide what to do. Never assume tools live in `vendor/bin`: the script also searches `tools/*/vendor/bin`, `.tools/*/vendor/bin`, composer global bin dirs, PATH and the repo's other git worktrees.

| Key | Values | Meaning |
|-----|--------|---------|
| `project` | `laravel` / `php` / `other` | `laravel` = `artisan` + `composer.json`. `php` = only `composer.json`. |
| `php` | `ok` / `missing` | PHP runtime on PATH of the host. |
| `vendor` | `present` / `missing` | Root composer dependencies installed. |
| `pint` | `ready` / `declared-not-installed` / `missing` | Found somewhere / listed in composer.json only / not listed. |
| `pint_bin`, `pint_source` | path, `project` `tools` `global` `path` `none` | Where it was found. Use `pint_bin` to run it. |
| `phpstan_bin`, `phpstan_source` | same | Same for PHPStan. Use `phpstan_bin` to run it. |
| `pint_elsewhere`, `phpstan_elsewhere` | path | Only when not found here but present in a sibling git worktree. |
| `phpstan_config` | file / `none` | `phpstan.neon`, `phpstan.neon.dist`, `phpstan.dist.neon`. |
| `phpstan_missing_includes` | paths / `none` | Files the phpstan config (and its nested includes) points to that do not exist. |
| `larastan` | `ready` / `no-config` / `no-extension` / `broken-config` / `declared-not-installed` / `missing` | See below. |

## When a tool is not detected: ask, then explain
Detection can miss unusual setups (custom path, container-only, IDE-managed). So for every tool that is not `ready`:
1. **Ask once** (one question per tool, in the user's language): "I did not find <tool> in this project. Is it installed somewhere I did not check (global, a container, another path)?" Offer: (a) it is installed at this path/command (user gives it), (b) it is not installed, (c) skip this tool.
2. **Answer (a)**: use the path or command the user gives, verify it runs (`--version`), and continue.
3. **Answer (b)** or no answer: tell the user how to install it, and ask before running anything:
   - Pint: `composer require --dev laravel/pint`
   - Larastan in the project: `composer require --dev larastan/larastan`, plus a `phpstan.neon` that includes `vendor/larastan/larastan/extension.neon` (level agreed with the user, e.g. `paths: [app]`).
   - Larastan isolated (the project keeps tools out of its own composer.lock, e.g. `tools/phpstan/composer.json`): `composer install --working-dir=tools/phpstan` using the project's documented command.
   - If `*_elsewhere` is set: say it exists in that other worktree, but do NOT borrow its binary (it would analyze a different checkout); recommend installing in this checkout (or, with the user's consent, copying/symlinking vendor in a throwaway worktree).
4. **Answer (c)**: skip and report `skipped (user)`.
Never install silently. Never edit composer.json/composer.lock without explicit confirmation.

## Larastan states
- `ready`: binary + larastan package + phpstan config that includes the larastan extension, and every include exists.
- `no-config`: installed but no phpstan config -> ask whether to create a minimal one; do not invent a level.
- `no-extension`: phpstan config does not include the larastan extension -> ask before editing it.
- `broken-config`: config includes files that do not exist (`phpstan_missing_includes`). This is the typical "half-installed tools project": phpstan would abort with `File '...' is missing or is not readable`. Report the exact missing paths and propose the project's documented install (e.g. `composer install --working-dir=tools/phpstan`). Ask first.
- `declared-not-installed` / `missing`: ask-then-explain flow above.

## Other decisions
- `project=other` -> not a PHP project: stop and say so.
- `project=php` -> not Laravel: ask the user whether to continue (this skill is Laravel-first).
- `php=missing` -> pick a runner with the user (see `references/pint-larastan.md`); Sonar can still run.
- `vendor=missing` -> suggest `composer install`; ask first.
- Each tool is independent: a missing one is skipped and reported as `not installed`, the others still run.

## Final report
Always list every tool with one status: `passed`, `fixed (confirmed)`, `failed`, `failed to run (setup)`, `not installed`, `unavailable` or `skipped`. A tool that did not run must never look like a pass.
