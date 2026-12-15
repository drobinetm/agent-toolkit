---
description: Validate and export the CV to a new DOCX file
agent: cv-writer
---
Build request: $ARGUMENTS

Before exporting, run `python -m cvstudio.cli validate`. Never overwrite `documents/master/template.docx`. Build to a new filename under `documents/generated/`. If the user requests it, run tests first. Explain that the result must be visually reviewed in LibreOffice/Word. PDF conversion is optional and requires LibreOffice installed locally.
