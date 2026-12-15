---
name: cv-content-editor
description: Edit or rewrite CV text while preserving verified facts, block IDs, links, and document layout constraints.
---
# CV Content Editor
- Read the master CV and relevant profile/project data before drafting.
- Improve clarity, grammar, specificity, and relevance without inventing achievements or metrics.
- Preserve each `<!-- block:pNNNN -->` marker exactly and in order.
- Keep existing hyperlink URLs and image/layout comments unchanged.
- If asked to add a new employer, responsibility, metric, technology, certification, or language level not supported by source files, ask for confirmation.
- Keep a neutral, credible voice. Avoid inflated adjectives and generic claims.
- For edits larger than a sentence, create a proposal copy and show a diff before applying.
- Format labels with `**bold**`. The builder applies run-level bold and refuses bold inside a hyperlink.
- Never use a blank spacing block as a text slot; add a paragraph through the derived-template procedure instead.
- Run formatting survives only where the builder rebuilds runs. Verify `w:b` in the output DOCX, not just the Markdown.
