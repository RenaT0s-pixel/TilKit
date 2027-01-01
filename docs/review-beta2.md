# Review of beta 1 and corrections in beta 2

| Finding | Correction |
| --- | --- |
| Duplicate text could remove distinct records when removal enabled. | Keep differing metadata unless explicit advanced override is selected. |
| Normalization could trim leading and trailing line breaks. | Preserve paragraph boundaries. |
| Whitespace around dictionary IDs caused ambiguous duplicates. | Validate IDs after trimming. |
| Dictionary covered only 523 locale terms. | Add 1,966 licensed CLDR short labels, with source hashes and provenance. |
| Dictionary could only be searched, not browsed. | Category filtering and 20-entry pages including symbol search. |
| Export options and interface were unclear for beginners. | Three-step workflow, preloaded example, before/after comparison, safe defaults. |

Remaining risks: duplicate matching is exact rather than semantic; warnings
are not spelling correction; the symbol-label collection is not a full lexical
dictionary; all bundled terms remain upstream_unreviewed. The local browser
adapter is a demonstration, not a substitute for Python verification. Test
Windows, mobile navigation and downloads in a real browser before release.
