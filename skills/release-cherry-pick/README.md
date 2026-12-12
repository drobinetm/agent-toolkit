# Skill: `release-cherry-pick`

Drives the [release-cherry-pick](https://github.com/drobinetm/release-cherry-pick) CLI in **host mode**: the agent that runs the skill is the tool's AI. When a release hits a merge conflict, the tool writes a request file, the agent answers with its own active model and tools, and the tool validates and applies the answer. No provider, model or API key to configure.

Works the same in Claude Code, OpenCode, Codex, Cursor and any agent that can run shell commands and read and write files.

**Order matters:** tasks that depend on each other are not chained in one run. The tool blocks a task that needs code only another unreleased task adds, so release the base task first, get it into staging, then the dependent ones.

Needs the `release-cherry-pick` CLI on the machine (see its repository). Never pushes or opens an MR unless the user explicitly asks.

## Install

```bash
npx skills add drobinetm/agent-toolkit --skill release-cherry-pick -a claude-code   # this project
npx skills add drobinetm/agent-toolkit --skill release-cherry-pick -g -a codex      # global, Codex
npx skills add drobinetm/agent-toolkit --skill release-cherry-pick -a opencode      # OpenCode
```

Or copy the folder to the directory your agent scans (see the [root README](../../README.md#install-per-agent)).
