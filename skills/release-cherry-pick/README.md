# Skill: `release-cherry-pick`

Drives the [release-cherry-pick](https://github.com/drobinetm/release-cherry-pick) CLI in **host mode**: the agent that runs the skill is the tool's AI. When a release hits a merge conflict, the tool writes a request file, the agent answers with its own active model and tools, and the tool validates and applies the answer. No provider, model or API key to configure.

Works the same in Claude Code, OpenCode, Codex, Cursor and any agent that can run shell commands and read and write files.

**Dependencies come first:** when a task needs code another task of the run adds, the tool releases the base first and stacks the dependent MR on it. MR descriptions are professional (title, bullets, what it resolves), in the language of `release.mrLanguage` (`en` by default, `es`), and never name the model or the agent.

Needs the `release-cherry-pick` CLI on the machine (see its repository). Never pushes or opens an MR unless the user explicitly asks.

## Install

```bash
npx skills add drobinetm/agent-toolkit --skill release-cherry-pick -a claude-code   # this project
npx skills add drobinetm/agent-toolkit --skill release-cherry-pick -g -a codex      # global, Codex
npx skills add drobinetm/agent-toolkit --skill release-cherry-pick -a opencode      # OpenCode
```

Or copy the folder to the directory your agent scans (see the [root README](../../README.md#install-per-agent)).
