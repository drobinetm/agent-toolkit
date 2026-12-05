---
name: laravel-quality-gate
description: Runs Pint, Larastan and a SonarQube MCP scan on ONLY the modified PHP files of a Laravel project, offers to fix failures after user confirmation, and optionally creates a well-argued commit formatted "[TASKID] text" where the task ID comes from the branch name. Use when the user says "run pint", "run larastan", "quality gate", "check my changes", "lint my modified files", "sonar on changed files", "commit with the task id", or wants to validate and commit Laravel work (artisan + composer.json present). Do NOT use for whole-project audits, non-Laravel PHP, non-PHP files, or when the user only asks for a plain git commit with no checks.
---

# Laravel Quality Gate

Default recommendation, not an override: explicit user instructions or a client's own standards win over anything below.

## Language
- This skill's instructions are in English and its default output is English.
- Reply in the language of the user's latest message (e.g. Spanish if they write in Spanish): summaries, questions, confirmations and issue explanations.
- Never translate commands, file paths, rule keys or tool output.
- Commit messages follow the repo's history language, default English, regardless of the chat language (see `references/commit-format.md`).

## When NOT to run
- No `artisan` + `composer.json` in the repo root -> not a Laravel project, stop.
- Whole-project scan requested -> out of scope (this skill only touches modified files).

## Workflow (read each reference right before its step)

0. **Preflight** -> `references/preflight.md`. Run `scripts/preflight.sh` to detect the project type and whether Pint and Larastan are really installed. It searches beyond `vendor/bin` (tools projects, composer global, PATH, sibling worktrees) and checks the phpstan config's includes. For every tool not detected, **ask the user** whether it is installed somewhere else; if not, tell them exactly how to install it and ask before running anything. Use the detected `pint_bin` / `phpstan_bin` in the next steps. Missing tools are skipped and reported as `not installed`; the rest still run.
1. **Scope** -> `references/modified-files.md`. Run `scripts/changed-files.sh`. Empty output -> report "nothing to check" and stop. Never pass directories or the whole project to any tool.
2. **Pint** -> `references/pint-larastan.md`. `php <pint_bin> --test <files>`. On failure show the diff and **ask for confirmation** before running `php <pint_bin> <files>`.
3. **Larastan** -> `references/pint-larastan.md`. `php <phpstan_bin> analyse --no-progress --error-format=raw <files>` (`phpstan_bin` comes from preflight; if `php=missing`, agree on a runner with the user first, see the reference). A setup/config failure is reported as `failed to run`, never as a pass. On errors propose concrete per-file fixes, **ask for confirmation**, apply, re-run (max 2 rounds, then report what remains).
4. **Sonar** -> `references/sonar-mcp.md`. First detect whether the agent (Claude Code, OpenCode) has the `sonarqube` MCP; if so, use it on the modified files. If it is not installed, tell the user to install the hosted SonarQube MCP server and skip the step as `not installed`. If it is installed, run the setup flow (`python3 scripts/sonar-mcp-setup.py check`): if analyzers are not persisted or PHP is not enabled, explain it, ask for confirmation, then do the whole repair for the user (`apply --yes`, ask them to reconnect the MCP, `wait`). If it still does not respond after that, retry, then report `unavailable` (do NOT tell the user to install it). The canary must pass before any "0 issues" is believed. Never report a pass you did not observe. Fixes need confirmation too.
5. **Re-verify** all three tools on the same file list after any fix, then print a summary table (tool / result / files).
6. **Commit (only if the user wants it)** -> `references/commit-format.md`. Detect the task ID with `scripts/task-id-from-branch.sh`, **show it to the user and confirm**, then commit only the checked files.

## Hard rules
- Every fix and every commit requires explicit user confirmation. No silent auto-apply.
- Only modified files (staged, unstaged, untracked; deleted excluded).
- Tool not detected (Pint, Larastan): ask the user where it is installed; if nowhere, explain how to install it (see `references/preflight.md`). Never install silently, never assume `vendor/bin` is the only location.
- Never push. Never add `Co-Authored-By` or any AI attribution to commits.
- Report failed or skipped checks honestly, with their output.
