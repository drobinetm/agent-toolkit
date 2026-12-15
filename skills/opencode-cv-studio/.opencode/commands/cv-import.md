---
description: Import another DOCX as a new layout-preserving CV workspace
agent: cv-designer
---
Source DOCX: $ARGUMENTS

Do not overwrite the current master. Explain that import generates a separate Markdown text layer and copies the DOCX as its template. Ask for a destination path if not specified, then use `cvstudio export <input.docx> --md <new-cv.md> --template-copy <new-template.docx>`. Run validation on the exported Markdown and note that layout-heavy documents require visual verification.
