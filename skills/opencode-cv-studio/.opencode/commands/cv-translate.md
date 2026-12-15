---
description: Produce a translated CV variant that keeps layout, block IDs and links intact
agent: cv-writer
---
Target language and optional scope: $ARGUMENTS

Translate `documents/master/cv.md` into the requested language. Never overwrite the master.

1. Write the variant to `documents/master/cv-<lang>.md` (e.g. `cv-es.md`) and build it with the same template:
   `cvstudio build --md documents/master/cv-es.md --template documents/templates/template-151.docx --out documents/generated/cv-es.docx`.
2. Keep every `<!-- block:pNNNN -->` marker, its order, and the `<!-- image/layout retained in template.docx -->`
   suffix. Translate only the text that precedes that suffix.
3. Keep every hyperlink URL byte-identical and in the same order — the builder rejects a changed link structure.
   Translate only the visible link text. If a block contains a link that does not belong in a CV, leave it and
   report it; it has to be removed in Word.
4. Keep every number, percentage and date value identical. Translate the surrounding words only.
5. Keep proper nouns and technology names in English: product names, certifications, employers, frameworks,
   languages. Translate role titles, section headers, bullets and narrative.
6. Spanish must be neutral and professional, not a regional variant, unless the candidate asks for one.
7. After building, convert both versions to PDF and compare page counts with the same renderer. Romance languages
   run 15–25% longer than English, so a translated CV can gain a page even at identical content. Report the delta
   with the section that spilled — do not silently accept it, and do not shorten facts to hide it.
8. Report any English left in the body (HTML comments do not count) and any block left untranslated on purpose.
