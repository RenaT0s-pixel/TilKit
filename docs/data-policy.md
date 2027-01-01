# Data policy

Only use datasets with documented permission for your intended use. Keep
source URL, author, version, license, date and verification status. Do not
scrape commercial dictionary websites or use private conversations without
permission. Do not label synthetic or unchecked entries as human_verified.

Bundled terms originate in CLDR, via ICU and release-48 annotation XML. The extraction scripts, source manifest and
Unicode-3.0 license accompany the original data. CLDR terminology is not a
general lexical corpus, and may use regional language conventions. Imported
dictionary CSV data remains in browser memory and is processed by a loopback
server per request; it is not written to disk by the Studio application.

Candidates for future lexical imports: Kaikki's Wiktionary-derived Kyrgyz
dataset (https://kaikki.org/dictionary/Kyrgyz/index.html), and specialized
open Kyrgyz NLP resources. Verify the exact source-specific license, attribution,
coverage and sense alignment before bundling anything. Beta 5 bundles separate Wiktionary definitions with license and per-sense attribution; no cross-language sense alignment is inferred. Cross-language alignment needs expert
review. Do not combine incompatible terms or claim a human review that has
not been performed. Keep training, validation and testing datasets separate.

Beta 5 retains a separate AI-assisted author draft (300 rows, CC-BY-4.0).
Unreviewed drafts and CLDR labels must not be treated as verified translations.
Original CLDR XML files and dictionary rows are unchanged; local corrections
are in dictionary_overrides.csv. Annotated export retains original PII. For
masking use clean mode and independently review remaining columns.

Tatoeba and Manas-UdS remain local-only; see review-beta5.md. Do not treat
Kaikki glosses as literal translations or evaluation text as training data.
