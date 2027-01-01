# Data license and provenance

## CLDR original data (2,489 rows)
Unicode-3.0. See UNICODE_LICENSE.txt. Sources:
- https://cldr.unicode.org/ and https://www.unicode.org/Public/cldr/48/
- https://github.com/unicode-org/cldr/tree/release-48/common/annotations

The 523 locale display names and 1,966 short symbol/emoji labels in
dictionary.csv and the 3 original XML snapshots are unchanged through beta 4.
Their SHA-256 values are recorded in docs/upstream-beta2.sha256.
The historical extract scripts preserve provenance; the release does not
re-generate or edit those sources.

dictionary_overrides.csv is a separate local layer. It reclassifies 376
technical symbols (math/arrow/geometric blocks, keycaps, punctuation and
technical arrow/shape emoji), and contains three local Russian naming changes.
The original values and reasons remain visible in the effective records.
All upstream annotations are context-specific labels, not general definitions.

## TilKit author draft (300 rows)

dictionary_curated.csv is an AI-assisted author draft requested by the project
initiator, not copied from an external dictionary. Source: TilKit draft, AI-assisted, unreviewed.
License: Creative Commons Attribution 4.0 International (CC-BY-4.0):
https://creativecommons.org/licenses/by/4.0/ (legal code:
https://creativecommons.org/licenses/by/4.0/legalcode).
Attribute the data to TilKit contributors, indicate changes if any, retain this
notice. Review status: draft_unreviewed. None of these entries was verified
by human language reviewers. The original code is MIT.

See docs/dictionary-review.md for the human review workflow.

## Kaikki/Wiktionary lexical records (8,693 displayed records; 8,704 upstream senses)

`dictionary_kaikki.csv` is an extract of the two user-supplied Kaikki
JSONL files. 4,614 English-edition upstream senses and 4,090 Russian-edition senses, 11 duplicate displayed senses consolidated (alternate_senses preserves upstream identifiers and attribution). 6,349 definitions, 1,250 upstream form_of records and 1,094 headword-equivalent glosses remain. Labels are extracted from source tags/topics and Russian abbreviations; original_gloss preserves the original gloss.
We retained Kyrgyz headword, part of speech, the original gloss strings
joined with semicolons, upstream sense ID, source URL, file SHA256 and a
link to the corresponding Wiktionary article/history. No cross-edition
sense alignment or generated translations. No examples/audio/images
or extra merged lexical datasets were imported.

Attribution: contributors to English and Russian Wiktionary, extracted by
Kaikki.org / Wiktextract; Tatu Ylönen, *Wiktextract: Wiktionary as
Machine-Readable Structured Data*, LREC 2022, pp. 1317–1325. Original
edition source pages:
- https://kaikki.org/dictionary/Kyrgyz/index.html
- https://kaikki.org/ruwiktionary/Киргизский/index.html
- https://kaikki.org/dictionary/ and https://kaikki.org/ruwiktionary/

Kaikki declares the same CC BY-SA / GFDL licensing as Wiktionary; this
extract uses the CC BY-SA 4.0 option:
https://creativecommons.org/licenses/by-sa/4.0/legalcode
https://en.wiktionary.org/wiki/Wiktionary:Copyrights
Retain the attribution links and this notice, indicate changes; the MIT code
license is not a replacement. The exact uploaded snapshots are identified
by hashes in docs/source-manifest-beta6.json. The source site updates over
time, so live counts/dates may differ. Entries are not independently reviewed;
individual upstream rights exceptions, if any, require further review.
