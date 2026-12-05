# Skill: `laravel-quality-gate`

[![License: MIT](https://img.shields.io/github/license/drobinetm/agent-toolkit)](../../LICENSE)
[![Claude Code](https://img.shields.io/badge/Claude%20Code-skill-D97757)](https://docs.claude.com/en/docs/claude-code/skills)
[![Focus](https://img.shields.io/badge/focus-Laravel%20quality-blue)](#)

Runs Pint, Larastan and a SonarQube MCP scan on **only the modified PHP files** of a Laravel project. It offers to fix failures after you confirm, and can optionally create a commit formatted `[TASKID] text`, where the task ID comes from the branch name.

## Install

With the [`skills` CLI](https://github.com/vercel-labs/skills) (any supported agent):

```bash
npx skills add drobinetm/agent-toolkit --skill laravel-quality-gate -a claude-code   # this project
npx skills add drobinetm/agent-toolkit --skill laravel-quality-gate -g -a opencode   # global, OpenCode
```

Or copy the folder to the directory your agent scans (see the [root README](../../README.md#install-per-agent) for every agent's path).

## When it triggers

Say things like "run pint", "run larastan", "quality gate", "check my changes", "sonar on changed files" or "commit with the task id" in a Laravel repo (`artisan` + `composer.json` present). It does not run for whole-project audits, non-Laravel PHP or plain commits with no checks.

## Requirements

- Laravel project, `git` and `php`.
- Pint and Larastan are detected (project, `tools/`, composer global, PATH); a missing tool is skipped and reported.
- Optional: the official `sonarsource/sonarqube-mcp` server connected to your SonarQube. The SonarQube URL and token live in an env file you edit; the skill never reads or prints them.

## Safety

- Nothing is fixed, installed or committed without an explicit confirmation.
- `scripts/sonar-mcp-setup.py apply` only changes anything with `--yes`, after a confirmed plan, and backs up the config first.
