# OpenCode CV Studio — project rules

## Non-negotiable rules
- Treat `documents/master/cv.md` and `data/profile.yaml` as editable content sources; treat `documents/master/template.docx` as the original layout source.
- Never invent employers, dates, job titles, technologies, certifications, metrics, achievements, language levels, or responsibilities.
- Distinguish stylistic rewriting from adding a factual claim. Ask the user to confirm any new fact before applying it.
- For edits to the existing design, preserve block IDs (`<!-- block:pNNNN -->`), paragraph order, existing hyperlink URLs, blank spacing blocks, and image/layout marker comments.
- Never overwrite the original DOCX. Export to `documents/generated/` with a new filename.
- Before applying a broad AI edit, show a diff and request explicit confirmation. Small changes may be proposed as patches but must not silently replace the master file.
- Do not upload the CV or personal data to an external service unless the user explicitly requests it. Model/provider choice is controlled by the user's OpenCode configuration.
- Keep factual content, job-specific tailoring, and visual presentation separate.

## Workflow
1. Inspect the relevant source files and requested outcome.
2. Propose changes grounded in verified content.
3. List unsupported/missing facts as questions rather than filling them in.
4. Review the diff; apply only after confirmation.
5. Run tests and build to a new DOCX path.
6. Tell the user to visually inspect the generated DOCX in LibreOffice or Microsoft Word. PDF export is a separate optional conversion step and depends on a local office suite.
