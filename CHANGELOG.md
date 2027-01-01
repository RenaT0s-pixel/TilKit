# Changelog

## 0.1.0b6 — audit regressions and privacy safeguards
- P0: clean-first PII export, explicit dangerous override, safe change metadata and report/preview masking; atomic homoglyph repairs and brand allomorphs.
- P1: conservative nested identifier inference and duplicate conflict details; Uzbek heuristics; UD token-similarity and containment exclusions; Kaikki types, labels, scripts and provenance-preserving duplicate consolidation; composite license metadata; preselected backend and cached token diagnostics.
- P2: accent-insensitive search, invisible-only empty rows, nullable uncertain score, logical/physical row numbering and shared split API/Studio ZIP.
- Chromium/Chrome smoke script and CI job updated; 13 reconstructed audit regression tests. See docs/review-beta6.md and docs/verification.md for measured performance, limitations and mandatory external review.

## 0.1.0b5 — real-source imports and safer identifier inference
- Import 8,704 Kaikki/Wiktionary definitions with per-sense provenance; 11,493 total entries, no fabricated aligned translations.
- Import original UD train/test splits, produce separate overlap-free-by-near-key candidates and an exclusion log.
- Reproducible source importer, checksums, manifest and full real-data language prediction audit. Manas (NC) and Tatoeba (missing attribution) remain local-only.
- Protect inferred identifier columns by default; display candidates in Studio and require an explicit option to ignore them.
- Keep CLDR unchanged; no new runtime dependencies.

## 0.1.0b4 — data-loss prevention
- P0: improve Kyrgyz/Russian/Kazakh language heuristics, cached scoring; preserve uncertain records by default; explicit strict filter and experimental labeling. Add licensed 200-sentence evaluation.
- P0: protect translations, labels, categories and provenance from identifier inference; only identifier names or ≥99% distinct integer/UUID fields are auto-ignored; report identifier collisions.
- P1: conservative ambiguous Latin Y/y, mixed-script root diagnostics and brand suffix exceptions.
- P1: expand opt-in PII masking to Luhn-valid cards, Kyrgyz PIN/passports, international phones and common bare domains.
- P1: bounded in-memory CLI path, batched SQLite writes, cached language scoring; reproducible speed benchmark.
- P1: local KGS Russian override and curated-before-annotation search tie-break.
- P2: split actual shares and >3 pp warnings; ordinary umask output permissions; disclose AI-assisted unreviewed dictionary source.
- Regression tests and acceptance limits: docs/review-beta4.md and docs/verification.md.

## 0.1.0b3 — independent QA corrections
- P0: identifier-aware deduplication, explicit compare fields; preserve provenance.
- P0: Kyrgyz homoglyph/keyboard diagnostics, opt-in repair, language heuristic/filter.
- P0: immutable CLDR data, 376 local symbol categories, terminology overrides and 300 CC-BY-4.0 unreviewed draft terms.
- P0: disk-backed streaming JSONL/TXT, configurable limits and invalid-row diagnostics.
- P1: opt-in HTML stripping, PII masking, length filters, near-duplicate reports, grouped deterministic split.
- P1: common annotated/clean export modes, BOM, CP1251, delimiter sniffing, flattened CSV and numeric spreadsheet safety.
- P1: warning/info severity, contextual joiners, clear option validation.
- P2: socket timeout, single version source, ISO-code/ё/short-query dictionary search.
- Automated verification, known limitations and migration notes: docs/review-beta3.md.

## 0.1.0b2 — local preview
- Preserve paragraph breaks, protect duplicate text with different metadata.
- Reject duplicate dictionary IDs after trimming whitespace.
- Expand licensed terminology collection from 523 to 2,489 entries.
- Search by symbol, category filters, paged browsing, source manifest.
- Gradient Studio, guided example, clearer before/after results, safe export defaults.
- Remains a beta pending browser and language acceptance testing.

## 0.1.0b1 — local preview
- Deterministic text normalization, Unicode diagnostics, exact duplicate groups.
- File import, export, JSON reports, Python API and CLI.
- Local web Studio with KY/RU/EN UI and importable dictionary.
- 523 upstream CLDR labels with Unicode-3.0 attribution and review status.
- Automated unit/integration/HTTP tests and CI configuration.
- Not yet a public release: language review and browser acceptance testing remain.
