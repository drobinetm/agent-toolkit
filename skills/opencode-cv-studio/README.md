# OpenCode CV Studio

A starter project for editing a CV with OpenCode while preserving the layout of the existing Word document. The project includes the user's current CV as the immutable layout template, a Markdown text layer with stable paragraph IDs, OpenCode agents/commands/skills, and a small Python CLI.

## Design principles

- **Content and design are separate.** Markdown is the text layer; the original DOCX is the layout source.
- **No invented facts.** The AI must ask before introducing new claims.
- **Review before apply.** Use proposal copies and diffs for substantial edits.
- **No destructive export.** Generated files go to `documents/generated/`; the source template is not overwritten.
- **Local-first.** The Python tool runs locally. Model/provider data handling depends on the OpenCode provider you configure.

## Project structure

```text
AGENTS.md
opencode.json
.opencode/
  agents/                 # CV writer, reviewer, designer
  commands/               # /cv-edit, /cv-tailor, /cv-review, /cv-export
  skills/                 # content editor, job assistant, ATS, designer, reviewer
data/profile.yaml         # structured career facts to verify and complete
documents/master/
  template.docx           # original layout source; do not overwrite
  cv.md                   # editable text with stable block IDs
  assets/                 # extracted assets when using export command
documents/templates/      # additional templates
  generated/              # proposed and exported documents
src/cvstudio/             # Python CLI and DOCX round-trip engine
tests/                    # initial regression tests
```

## Requirements

- Python 3.10+
- OpenCode installed
- LibreOffice or Microsoft Word for visual inspection; LibreOffice is needed for optional PDF conversion

## Install (Linux/macOS)

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e '.[dev]'
```

## First run

```bash
# Validate that the paragraph IDs are still in order
cvstudio validate

# Build a fresh DOCX, leaving the original template untouched
cvstudio build --out documents/generated/cv-review.docx

# Run tests
pytest
```

If you do not install the CLI as a package, run it with `PYTHONPATH=src python -m cvstudio.cli validate` and `PYTHONPATH=src python -m cvstudio.cli build`.

## OpenCode workflow

Run OpenCode from this repository root so it can discover `AGENTS.md`, `opencode.json`, `.opencode/agents/`, `.opencode/commands/`, and `.opencode/skills/`.

Examples:

- `/cv-review Revisa el CV actual para una oferta backend Python` — review only; does not change the master.
- `/cv-edit Reescribe el resumen profesional para destacar arquitectura backend sin añadir hechos nuevos` — prepares a proposed edit and diff.
- `/cv-tailor [pega aquí la descripción de la oferta]` — maps requirements to evidence and proposes a tailored version.
- `/cv-export Genera una copia para revisar` — validates and exports to a new DOCX.

Choose your model/provider using your normal OpenCode configuration. This repository intentionally does not hard-code an API key or provider. Check provider privacy and retention settings before sending personal CV content to a hosted model.

## Editing rules and limitations

1. Edit text only after the relevant `<!-- block:pNNNN -->` marker; never delete, duplicate, reorder, or renumber markers.
2. Preserve image/layout comments and blank blocks; they may represent spacing or graphics retained by the DOCX template.
3. Keep existing hyperlink URLs and their structure unchanged in the Markdown editor. Update links in Word or extend the importer intentionally.
4. The current importer edits existing paragraph text. It is **not** a general Word authoring engine: it cannot reliably add arbitrary paragraphs, tables, images, or new inline link structures from Markdown.
5. When replacing text in a paragraph with mixed formatting, the original XML may apply the first run's formatting to the replacement. Inspect substantial edits in Word/LibreOffice.
6. The provided ATS skill can recommend a separate ATS-first design, but this starter currently includes only the original design-preserving template. Do not claim a DOCX is ATS-perfect without testing it.
7. PDF export is not implemented in the Python CLI. If LibreOffice is installed, use it after reviewing the DOCX, for example: `libreoffice --headless --convert-to pdf --outdir documents/generated documents/generated/cv-review.docx`.

## Safe workflow for AI edits

1. Ask the model to propose the changes, not apply them directly.
2. Inspect the proposed diff and confirm every new factual claim.
3. Apply approved text to a copy of `cv.md`, preserving every block ID.
4. Run `cvstudio validate` and `pytest`.
5. Export to a new DOCX path.
6. Inspect the document visually before sending it to an employer.

## Security

This repository contains personal information from a CV. Keep it private, do not commit it to a public repository, and avoid sharing it with external providers unless you accept their data-handling terms. Add a private Git remote only after reviewing the repository contents.
