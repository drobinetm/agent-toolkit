# Commit format

Only when the user asks to commit (or accepts the offer after the checks pass).

## Task ID from the branch
```bash
scripts/task-id-from-branch.sh            # current branch; prints ID or nothing
```
- Default pattern: letters, dash, optional single letter, digits (`feature/XX-T40-login` -> `XX-T40`, `ABC-123_fix` -> `ABC-123`), output uppercased.
- Override with `TASK_ID_REGEX` (POSIX ERE) when a project uses another shape.
- Known false positive: `feature/add-v2-login` -> `ADD-V2`. Therefore **always show the detected ID and ask the user to confirm** before using it.
- No ID found -> normal commit, no brackets.

## Message
With ID:
```
[XX-T40] Validate login payload before hitting the repository

Why: invalid payloads reached the repository and surfaced as 500s.
What: add FormRequest rules, adapt LoginController, fix Pint style issues.
Checks: pint OK, larastan OK (level N), sonar OK | skipped (unavailable).
```
Without ID: conventional commit (`fix:`, `feat:`, `refactor:`, `chore:`...) with the same body shape.

Rules:
- Subject: imperative, <= 72 chars, says what changed and not just "fix stuff".
- Body is mandatory: why, what, and the check results actually observed. Skipped checks are stated as skipped.
- Stage only the files that were checked (`git add -- <files>`); never `git add -A`. Mention any other modified file left out.
- Language of the message: follow the repo's history; default English.
- No `Co-Authored-By`, no AI attribution lines, no push.
- Show the final message to the user and get confirmation before running `git commit`.
