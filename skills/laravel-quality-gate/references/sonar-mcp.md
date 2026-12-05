# SonarQube MCP scan on modified files

The skill uses the SonarQube MCP server of the host agent (Claude Code, OpenCode). It never calls Sonar by other means (no CLI, no raw HTTP).

## 1. Detect the MCP (do this first)
Look for tools of a server named `sonarqube`:
- Claude Code: tools named `mcp__sonarqube__*` (they may be deferred: search for them with the harness tool-search, query `sonarqube`, and load the schema before calling).
- OpenCode: tools named `sonarqube_*`.
- Any other naming: a server/tool set whose tools include `analyze_code_snippet`, `analyze_file_list` or `run_advanced_code_analysis`.

Outcomes:
| Situation | Action |
|-----------|--------|
| No sonarqube tools exist at all | Mark Sonar `not installed`. Tell the user (in their language) to install the hosted SonarQube MCP server, see "Install message". Continue with Pint and Larastan. |
| Tools exist but calls fail ("initializing", timeout, connection error) | NOT a missing install. Retry up to 3 times with a pause, then mark `unavailable (<error>)` and say the server is installed but not responding (e.g. analyzers still downloading, container or token problem). Do not tell the user to install it. |
| Tools exist and respond | Run the scan below. |

## 2. Pick the analysis tool
1. `analyze_file_list` or `run_advanced_code_analysis` if exposed: one call for the whole modified-file list.
2. Otherwise `analyze_code_snippet` (deprecated upstream) once per file. Verified parameters: `fileContent` (required, full file), `language` (`php`), `scope` (`MAIN` | `TEST`), optional `projectKey`, optional `codeSnippet` (omit it so the whole file is reported).

## 2a-bis. Known cause of "0 issues" (verified in the MCP's own log)
The SonarQube MCP container downloads its analyzers (plugins) from the SonarQube Server in the background at every start (`/app/storage/plugins`, log: `/app/storage/logs/mcp.log`). Each plugin takes minutes; a plugin whose download fails is NOT retried and its language is silently not enabled (`Found N plugins, enabled languages: [...]` without PHP). `analyze_code_snippet` then succeeds with `issueCount: 0` for that language. A container started with `--rm` and no volume repeats this on every start.
- Early calls fail with "Server initialization is taking longer than expected" while downloads are pending (30 s wait).
- Fix: a persistent volume at the storage path (`-v sonarqube-mcp-storage:/app/storage`) so analyzers are downloaded once and reused. The skill automates it, see "Setup flow" below. Do the whole flow for the user; do not hand them a manual to-do list.
- The canary (2b) catches the broken state even when the container log is not readable.

## 2a-ter. Setup flow (run BEFORE the first Sonar scan of a session, once the MCP tools are detected)
Uses `scripts/sonar-mcp-setup.py` (python3, stdlib only; works with podman or docker).
1. `python3 scripts/sonar-mcp-setup.py check`. Read the lines:
   - `config=... container=yes persistent_storage=no` -> the config has the problem. Go to 2.
   - `container=<id> php=NOT-enabled` -> analyzers for PHP are not loaded in that running container (download pending or failed). Go to 2 if storage is not persistent, otherwise go to 4.
   - `container=no` (npx/jar/remote MCP) -> the volume fix does not apply; rely on the canary and the server-side route (2a table).
   - `sonarqube_mcp_config=none` -> not installed: use "Install message" below.
2. Explain the problem and the fix in the user's language in 3-4 lines (analyzers are re-downloaded at every start, can fail silently, PHP gets 0 issues) and **ask for confirmation** to edit the MCP config. Show the dry-run: `python3 scripts/sonar-mcp-setup.py apply` (changes nothing).
3. On a yes: `python3 scripts/sonar-mcp-setup.py apply --yes`. It backs up the config file, adds `-v sonarqube-mcp-storage:/app/storage` before the image, creates the volume and seeds it with analyzers already downloaded by any running MCP container (so the first start is fast). Report the `backup=` path. Then tell the user the agent must pick up the new config. An agent cannot do this for its own MCP server, and **a reconnect inside the running session is not enough**: it reuses the config cached at session start (verified: after restarting the MCP container in the same Claude Code session, the new container had no volume). Ask the user to fully restart the agent session (new Claude Code session; restart OpenCode), and to reconnect via `/mcp` only as a first attempt.
4. In the new session: `python3 scripts/sonar-mcp-setup.py check` and require `storage_volume=mounted` on the running container (`warning=config has the volume...` means the old config is still running: ask for a full restart again). Then `python3 scripts/sonar-mcp-setup.py wait --language php`. It polls until PHP is enabled (measured: about 5.5 min on a cold start with a seeded volume vs 20+ min without; allow up to 30 min; exit 2 = timeout, then read `/app/storage/logs/mcp.log` for `Failed to download plugin` and restart the agent session to retry). Run the canary (2b) before trusting results.
Never edit the config without a confirmed yes. Never print or ask for the token. The script never reads env files.

OpenCode note: it has two config layouts (V1 `mcp.<name>`, V2 `mcp.servers.<name>`); the script checks both. JSONC files it cannot parse are reported as a `note=`; in that case show the user the exact `-v` line to add.

## 2b. Canary check (mandatory before trusting a result of 0 issues)
Observed on this setup: `analyze_code_snippet` responded successfully but returned `issueCount: 0` for obviously bad PHP (`eval($_GET['x'])`, hardcoded password, unused variable, identical if/else branches). A response is not proof the PHP analyzer is loaded (the server downloads analyzers in the background).

Before the real scan, analyze this canary once (`language: php`, `scope: MAIN`):
```php
<?php
function f($a) {
    $unused = 5;
    if ($a == 1) { return 1; } else { return 1; }
    eval($_GET['x']);
}
```
- Canary returns >= 1 issue -> analyzer is ready, scan the real files. (Observed on a working setup: `php:S3923`, `php:S1763`, `php:S1481`.)
- `analyze_code_snippet` returned only regular issues (bugs, code smells) in the verified run. It did NOT report `eval($_GET[...])` nor `$password = "literal"`. Verified with `show_rule`: both are rules of type **SECURITY_HOTSPOT** (`php:S1523`, `php:S2068`), not issues. Inference (not proven for every case): this tool does not return hotspots. Say so in the report; never present local results as a security review.
- `search_security_hotspots` `files` filter takes repo-relative paths (`app/Foo.php`), verified with a file known to have hotspots. Query files one at a time: a single call with two files timed out once (`HttpTimeoutException`, cause not determined). A file that is new or uncommitted returns 0 hotspots simply because the server has never analyzed it: report "not analyzed yet", not "no hotspots".
- Hotspots come from the server side: `search_security_hotspots` with `projectKey` (and `branch` or `pullRequest`, optional `files`) lists the hotspots of the last CI analysis (works on the tested instance). Include that lookup in the report, labelled as "from the last CI analysis", and never for uncommitted files.
- Canary returns 0 issues -> mark Sonar `unavailable (analyzer not ready)`. Do NOT report the real files as clean. Optionally retry later.

Server-side complement (real data, but from the last CI analysis, not local edits): `search_sonar_issues_in_projects` with `projectKeys` and `files` (component keys of the modified files) can list known open issues for those files. Label it as such.

## 2a. Which source of truth to use
| Source | Reflects | Status on the tested setup |
|--------|----------|----------------------------|
| `analyze_code_snippet` (local engine in the MCP) | the exact local file content | Returned 0 issues for PHP, JS and Python on code with obvious defects: engine not functional there. Trust it ONLY if the canary (2b) finds issues. |
| `analyze_file_list` / `run_advanced_code_analysis` | local files, richer/cross-file | Not exposed by that MCP server. Use first if present. |
| `search_sonar_issues_in_projects` with `branch` or `pullRequest` | the server's analysis of that branch/PR | Works. Only has data after CI analyzed the pushed branch/PR; never covers uncommitted files. Use `inNewCodePeriod` to focus on new issues. |

If the local engine fails the canary and the work is not pushed yet, report Sonar as `unavailable` and say the server-side check is possible only after the branch/PR is analyzed by CI (the skill never pushes).

## 2c. Practical notes (observed against a real hosted instance)
- `projectKey`: prefer `sonar-project.properties` (`sonar.projectKey`); confirm with `search_my_sonarqube_projects` (`q` = project name). Never reuse another project's key.
- `analyze_code_snippet` takes ~20 s per file; analyze files sequentially and say so.
- `search_sonar_issues_in_projects`: pass EITHER `projectKeys` OR `files` (component keys, format `<projectKey>:<repo-relative path>`), never both: mixing them returns HTTP 400 "All components must have the same qualifier". Use `files` alone for per-file lookups.
- Server-side results describe the last CI analysis of the branch, not uncommitted or new files. A new file legitimately has no server issues.

## 3. Steps
1. Resolve `projectKey`: `.sonarlint/connectedMode.json` -> `sonar-project.properties` (`sonar.projectKey`) -> CI files. If none, omit it (organization default profiles apply) and say so.
2. For each modified file: read its full content, `scope: TEST` when the path starts with `tests/`, else `MAIN`.
3. Report per file: rule key, severity, line, message, grouped by severity.
4. Offer fixes, ask confirmation, apply, re-analyze the file.

## 4. Install message (when not installed)
Say, translated to the user's language:
> The SonarQube MCP server is not available in this agent. Install SonarSource's official `sonarsource/sonarqube-mcp` and connect it to your SonarQube instance. It needs `SONARQUBE_URL` and `SONARQUBE_TOKEN` (user token from My Account > Security) in an env file that only you edit, and a **persistent volume** at `/app/storage` so its analyzers are downloaded once (without it they are re-downloaded at every start, can fail silently and PHP scans report 0 issues). I skipped the Sonar step; Pint and Larastan ran normally.

Config to offer (container via podman or docker; image tag should match the SonarQube Server line per SonarSource's docs, `latest` also works):
- Claude Code (`~/.claude.json` or `claude mcp add`): `command: podman`, `args: ["run","-i","--rm","--init","--env-file","<path-to-env-file>","-v","sonarqube-mcp-storage:/app/storage","docker.io/sonarsource/sonarqube-mcp"]`.
- OpenCode: `"type": "local"` with `command: ["podman","run","-i","--rm","--init","--env-file","<path-to-env-file>","-v","sonarqube-mcp-storage:/app/storage","docker.io/sonarsource/sonarqube-mcp"]`. Current OpenCode docs put local servers under `mcp.servers.<name>` and use `disabled` instead of `enabled`; older versions use `mcp.<name>` with `enabled`. Follow the layout the user's existing `opencode.json` already uses.
- Doc check: the OpenCode `environment` values do not expand `$VAR`, so keep the token in the env file, not in the JSON.

Offer to write the config for them. Only edit after an explicit yes, with a backup, and never print or request the token value in chat. After editing: reconnect/restart the MCP, then `wait` (see Setup flow step 4).

## Rules
- Never report "no issues" for a scan that did not run.
- Local file analysis is not the project's server-side quality gate; do not present it as such. `get_project_quality_gate_status` and `search_sonar_issues_in_projects` reflect the last CI analysis, not local changes.
