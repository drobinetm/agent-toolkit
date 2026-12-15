---
name: job-application-assistant
description: Analyze a job description and tailor a CV to the role using evidence the candidate confirmed. Use when tailoring a CV to a vacancy, extracting JD requirements, deciding what to do with a technology the CV does not mention, or writing experience for confidential private-client work.
---
# Job Application Assistant

## Workflow
1. Extract role, seniority, core responsibilities, required/preferred skills, domain, language, and location constraints from the job description.
2. Build a requirement-to-evidence matrix using exact CV block IDs and profile data.
3. Tailor summary and reorder existing skills/experience where justified.
4. Clearly separate matched evidence, partial evidence, and gaps.
5. Never imply the candidate has a skill just because the job description asks for it.
6. Preserve the original CV; save a tailored proposal as a separate file.
7. If the job ad is not provided or cannot be accessed, ask the user to paste its text.

## Authority order (highest first)
1. **The candidate's explicit statements.** When the candidate confirms a fact about their own history, that is
   verified evidence. Apply it; do not re-litigate it or demand proof again.
2. **`documents/master/cv.md` and `data/profile.yaml`** — the record of what has already been claimed.
3. **The job description** — the target, never evidence of the candidate's past.

Follow the user's indications about their own experience. Confirm what is genuinely ambiguous, then act on the
answer. Do not stall an explicit instruction behind repeated verification.

## Never write market trends
A CV records history, not demand. Do not add a technology, framework, version, or buzzword because it is current
on the internet, popular in job ads, or "what the market asks for". If the candidate names a product generation,
use the name they used: ".NET Core" and ".NET 8" are different claims. If a version is unknown, omit it — never
infer one from what is fashionable.

## Technology missing from the CV, confirmed by the candidate
When the candidate confirms a technology that is absent from the CV:
1. Do not stop at the skills list. Write it into the **FREELANCER** experience section as working prose.
2. Describe what the candidate built, produced, or resolved with it — capability and outcome. Contribution first,
   no sentence that explains where it was applied.
3. Never name clients, projects, or referenceable engagements: unlisted work is private-client work.
4. Then list every technology touched in the chat reply, each with its official documentation URL. Documentation
   links belong in the chat or a side file, never inside the CV (the DOCX round-trip only preserves hyperlinks
   that already exist in the template; a new Markdown link breaks the structure check).

A technology the candidate has not confirmed stays a gap. Ask once, record the answer, and never promote a gap
into a claim.

## Private-client work
Work that is absent from the CV was done for private clients under confidentiality. Do not ask for client names,
and never invent one to fill a gap. Write qualitatively unless the candidate supplies figures; unsupported metrics
are fabrication even when they look impressive.

## Engine and layout (verified 2026-10-27)
- Block IDs are **positional**: `docx_roundtrip.py:233` enumerates `body.iter(w:p)`, and the CV body lives inside
  tables (150 paragraphs, only 2 at body level). Inserting one paragraph renumbers every block after it.
- Never turn a blank spacing block into a text slot. It is layout, not a free paragraph.
- To add a working paragraph: copy the layout into `documents/templates/`, clone a sibling paragraph with the same
  role (`List Paragraph` + `numPr` for a bullet), leave it one run holding an **empty `<w:t>`** — a run without
  `w:t` fails the build with "0 formatted/link segments" — re-export to regenerate the Markdown, then write the text.
  Never overwrite `documents/master/template.docx`.
- Formatting is per-run. Mark labels with `**bold**` in the Markdown; the builder rebuilds the runs and refuses bold
  inside a hyperlink (link relationships live in the package, not in Markdown).
- `set_group_text()` writes a paragraph's whole text into its FIRST run. Anything it does not rebuild inherits that
  run's weight, which is why labels bleed bold into values. If a label must be bold, mark it; do not assume the
  template's existing bold survives.
- `export` does not re-emit `**`: a paragraph round-tripped through export loses bold until markers are restored.
- The candidate inspects DOCX files in LibreOffice or Word, and **that application re-saves the file** (observed:
  a 151-paragraph build came back as 197 paragraphs with the hyperlinks flattened to text, signed
  `Application>LibreOffice`). Never use an inspected artifact as a layout source or as evidence of paragraph count —
  regenerate from `documents/master/cv.md` plus the template and compare against the Markdown instead.
- Before shipping any engine change: rebuild the reference CV, diff per-paragraph text against the previous output,
  run `pytest`, and state the delta. Then verify `w:b` flags in the generated DOCX, not just the Markdown.

