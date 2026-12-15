---
description: Propose a safe edit to the master CV
agent: cv-writer
---
Request: $ARGUMENTS

Read `AGENTS.md`, `documents/master/cv.md`, and relevant `data/` files. Identify the exact paragraph block(s) to change. Draft the proposed replacement while preserving all block IDs, hyperlinks, and image/layout comments. If a new factual detail is not present in the source, ask for confirmation. Save a proposal copy under `documents/generated/proposals/`, then show a concise unified diff. Do not apply it to the master until the user explicitly approves.
