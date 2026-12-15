---
description: Write a cover letter for one job description from verified CV facts
agent: cv-writer
---
Target job description or URL/text: $ARGUMENTS

Write ONE letter for ONE offer. A generic letter is worse than no letter.

## Structure
`documents/templates/letter-template.docx` is the layout (US Letter, Calibri 11, 1" margins, 14 paragraphs).
`documents/templates/letter-template.md` is its editable text layer with 14 stable block IDs. Copy that Markdown
next to the output, fill it, and build:

```
PYTHONPATH=src .venv/bin/python -m cvstudio.cli build \
  --md documents/generated/letters/<company>-<role>-<date>.md \
  --template documents/templates/letter-template.docx \
  --out documents/generated/letters/<company>-<role>-<date>.docx
```

The block count is fixed. If a letter does not fit in three body paragraphs, tighten the letter — do not add
paragraphs, because inserting one renumbers every block after it.

## Rules
1. Map the ad's requirements to evidence in `documents/master/cv.md`, citing block IDs. Never claim a skill,
   metric, client, certification, or language level the source does not show. A technology the candidate confirmed
   in conversation counts; a technology the ad merely asks for does not.
2. Keep the header block (p0003–p0006) exactly as shipped: name, mobile, email, portfolio. It already carries the
   verified contact data from the master CV. Never restore the fields of the archived 2025 letter — it declared
   `RESIDENCE: BIELORRUSIA` and a +375 phone number.
3. Body paragraphs, in this order: (a) the role, the company, and the single strongest verified match; (b) one
   concrete engagement with a verified outcome, naming only technologies present in the CV; (c) how that maps to
   two or three requirements in the ad's own vocabulary, then availability and contract modality.
4. Private-client work is confidential: never name a client, project, or referenceable engagement. No metric the
   candidate did not supply.
5. Do not paper over a gap. If the ad demands something absent from the CV — residency, a runtime version, a
   certification — report it to the candidate in the chat instead of writing around it.
6. Language: mirror the language of the ad. Spanish ads get neutral professional Spanish with technology names in
   English, in the register of the target country — not a literal translation of an English letter.
7. Never overwrite an existing letter. Show the Markdown before building, and tell the candidate to inspect the DOCX
   without saving it back — LibreOffice rewrites the file on save.

## Checklist before building
- Every technology named appears in `documents/master/cv.md`.
- No client, project, or engagement is named.
- Every number was supplied by the candidate.
- Three body paragraphs, one page.
- No "passionate developer", no flattery, no adjective the CV cannot back.
