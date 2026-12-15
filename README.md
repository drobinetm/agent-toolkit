# agent-toolkit

[![License: MIT](https://img.shields.io/github/license/drobinetm/agent-toolkit)](LICENSE)
[![Agent Skills](https://img.shields.io/badge/format-Agent%20Skills%20(SKILL.md)-blue)](#skills)

Open tools for AI coding agents: portable skills today, with MCP servers, plugins and hooks planned. Skills use the open `SKILL.md` format (a folder with YAML frontmatter holding `name` and `description`), so they are not tied to a single agent.

## Skills

| Skill | What it does |
|---|---|
| [prompt-optimizer](skills/prompt-optimizer/README.md) | Creates, optimizes, diagnoses and fixes prompts and system prompts for any model using a 6-lever method. |
| [precise-research](skills/precise-research/README.md) | Research and fact-checking discipline: verify against current documentation before answering. |
| [token-discipline](skills/token-discipline/README.md) | Keeps context and token usage low without losing technical accuracy. |
| [laravel-quality-gate](skills/laravel-quality-gate/README.md) | Runs Pint, Larastan and a SonarQube scan on only the modified PHP files of a Laravel project, and can create a `[TASKID]` commit. |
| [release-cherry-pick](skills/release-cherry-pick/README.md) | Releases tasks onto a release branch with the release-cherry-pick CLI, using the agent's own model to resolve conflicts. |
| [opencode-cv-studio](skills/opencode-cv-studio/README.md) | OpenCode bundle + CLI (Python): edits a CV in Markdown while preserving the layout of the source DOCX, with agents, commands and a `cvstudio` CLI. |

> `opencode-cv-studio` is not a portable skill: it is an OpenCode bundle shipped with a Python package, so it has no root `SKILL.md`. It is listed here because it lives under `skills/` with the rest. Its own README explains the install (`pip install -e '.[dev]'` plus the `.opencode/` folder).

## Quick install (any agent)

The [`skills` CLI](https://github.com/vercel-labs/skills) installs a skill into one or more agents and puts it in the right directory for each.

```bash
# See what this repo offers
npx skills add drobinetm/agent-toolkit --list

# Install one skill into the current project, for specific agents
npx skills add drobinetm/agent-toolkit --skill prompt-optimizer -a claude-code -a codex

# Install globally (all projects)
npx skills add drobinetm/agent-toolkit --skill prompt-optimizer -g

# Manage
npx skills list
npx skills update
npx skills remove prompt-optimizer
```

Useful flags: `-g` global, `-a <agent>` target agent, `-s <skill>` pick a skill, `--copy` copy files instead of symlinking, `-y` skip prompts. Run `npx skills --help` for the current list. The CLI collects anonymous install telemetry; set `DISABLE_TELEMETRY=1` or `DO_NOT_TRACK=1` to turn it off.

## Install per agent

If you prefer not to use the CLI, copy the skill folder to the path your agent scans. Replace `<skill>` with the folder name (e.g. `prompt-optimizer`).

| Agent | Project path | Global (user) path | Guide |
|-------|--------------|--------------------|-------|
| Claude Code | `.claude/skills/<skill>/` | `~/.claude/skills/<skill>/` | [Skills docs](https://code.claude.com/docs/en/skills) |
| Codex (CLI / IDE) | `.agents/skills/<skill>/` | `~/.agents/skills/<skill>/` | [Codex skills](https://developers.openai.com/codex/skills) |
| Gemini CLI | `.gemini/skills/<skill>/` or `.agents/skills/<skill>/` | `~/.gemini/skills/<skill>/` or `~/.agents/skills/<skill>/` | [Gemini CLI skills](https://geminicli.com/docs/cli/skills/) |
| GitHub Copilot | `.github/skills/<skill>/`, `.claude/skills/<skill>/` or `.agents/skills/<skill>/` | `~/.copilot/skills/<skill>/` or `~/.agents/skills/<skill>/` | [About agent skills](https://docs.github.com/en/copilot/concepts/agents/about-agent-skills) |
| Cursor | `.cursor/skills/<skill>/` or `.agents/skills/<skill>/` | `~/.cursor/skills/<skill>/` or `~/.agents/skills/<skill>/` | [Cursor skills](https://cursor.com/docs/context/skills) |
| OpenCode | `.opencode/skills/<skill>/`, `.claude/skills/<skill>/` or `.agents/skills/<skill>/` | `~/.config/opencode/skills/<skill>/`, `~/.claude/skills/<skill>/` or `~/.agents/skills/<skill>/` | [OpenCode skills](https://opencode.ai/docs/skills/) |

> Paths were taken from each agent's documentation (checked 2026-10-05). Agents change these locations between releases; if a skill does not show up, check the linked guide first. `.agents/skills/` is the most widely shared location, so it is the safest project-level choice for a multi-agent team.

### Claude Code

```bash
git clone https://github.com/drobinetm/agent-toolkit.git
cp -r agent-toolkit/skills/prompt-optimizer ~/.claude/skills/        # global
cp -r agent-toolkit/skills/prompt-optimizer .claude/skills/          # per project
```

Run `/reload-skills` (or restart the session) after adding a new skill folder, then let it trigger from its description or invoke it by name.

### Other agents

Copy the skill folder to the path in the table above. OpenCode also reads `.claude/skills/` and `.agents/skills/`, and Cursor also loads skills from Claude and Codex directories. The skill `name` must match its folder name, lowercase with single hyphens.

## How skills are structured

```
skills/<skill-name>/
  SKILL.md        # frontmatter (name, description) + workflow
  README.md       # the skill's own documentation
  DECISIONS.md    # design decision log
  references/     # material read on demand (optional)
```

## Repository layout

```
.
├── skills/        # portable skills
├── mcps/          # MCP servers (planned)
├── plugins/       # plugins (planned)
└── hooks/         # agent hooks (planned)
```

## Contributing

Add the project under the right category, give it its own `README.md`, add a row to the table above, and check a skill is detected with `npx skills add . --list`.

## License

MIT — see [LICENSE](LICENSE).
