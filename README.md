# TilKit

**AI speaks our language.** Local, open-source preparation of Kyrgyz and
multilingual text datasets. Version **0.1.0b6** — public beta preview, not a stable release.

TilKit normalizes and audits text, detects duplicates, preserves provenance,
exports datasets, and provides a searchable terminology collection. It does not
train an AI model, translate or certify spelling. Language identification and
Kyrgyz diagnostics are conservative heuristics, not linguistic guarantees.

## Run Studio

Python 3.11+; no third-party runtime dependencies or API keys.

1. Clone this repository (`git clone https://github.com/RenaT0s-pixel/TilKit.git`) or download and extract the ZIP from GitHub.
2. Windows: double-click `start_windows.bat`. macOS/Linux: `python3 run.py`.
3. Open `http://127.0.0.1:8765` if the browser does not open.
4. Use the bundled example, then choose **Очистить и проверить**. Results display
   text, language, warnings, groups and export mode. Advanced options are explicit.

Studio accepts TXT/CSV/JSONL up to 10 MiB and 100,000 records. The CLI reads TXT/JSONL incrementally; the backend is selected before decoding: auto uses RAM for at most 32 MiB and a conservative upper bound of 300,000 rows (minimum of byte size and configured row limit), otherwise a temporary SQLite database. Use --backend memory or sqlite to select explicitly; explicit memory selection is not a memory guarantee. Both
backends share the same processing core. The CLI supports higher configurable
limits (default 1 GiB / 10 million records). CSV remains bounded; place the
system temp directory on a disk with sufficient free space (TMPDIR on Linux).
Studio binds to loopback only, with a 30-second socket timeout; it is not a
public production server.

## CLI and API

```bash
# Install (a suitable setuptools build environment is required), or use PYTHONPATH=src.
python -m pip install .
tilkit --version
tilkit audit examples/sample.jsonl --report audit.json
tilkit clean examples/sample.jsonl --drop-duplicates --near-duplicates --output clean.jsonl --export-mode clean --report report.json
tilkit clean examples/sample.jsonl --skip-invalid --fix-homoglyphs --language-filter ky --compare-fields source --output ky.jsonl
tilkit clean dataset.csv --encoding cp1251 --output utf8.csv --bom --spreadsheet-safe
tilkit split examples/sample.jsonl --output-dir partitions --ratios 0.8,0.1,0.1 --seed 42 --export-mode clean
tilkit dictionary lookup Кыргызстан
tilkit dictionary lookup KGS
tilkit dictionary lookup → --category symbol
tilkit dictionary info
```

CLI refuses input overwrites and existing output paths unless `--overwrite`.
Temporary output files are staged before publication. Limits can be changed with
`--max-bytes` and `--max-records` for JSONL/TXT; CSV retains 10 MiB / 100k limits.
JSONL empty/broken lines are invalid (including missing text or non-string text).
With `--skip-invalid` they are reported by source row; without it processing aborts.

```python
from tilkit import parse_dataset, process_dataset, Options, export_dataset, audit_text
dataset = parse_dataset('{"id":1,"text":"Салам"}\n{"id":2,"text":" Салам "}', "jsonl")
r = process_dataset(dataset, options=Options(drop_duplicates=True))
assert r.report["output_rows"] == 1
assert r.report["ignored_identifier_fields"] == ["id"]
assert any(f["kind"] == "ky_homoglyph" for f in audit_text("кѳл"))
print(export_dataset(r, export_mode="clean").decode())
```

### Duplicate matching

With `compare_fields=None`, only a small exact-name set (id, _id, uuid,
guid, index, row, row_id; case insensitive) is ignored automatically.
Nested paths (e.g. meta.id) and suffix-like identifiers are suggestions. Value-based candidates require at least 100 records and distinct UUIDs or integers with ≥90% uniqueness and ≥90% monotonic transitions. They are
suggestions reported in `identifier_candidates` and remain protected by
default. Explicit `--infer-identifier-fields` (Studio advanced checkbox)
enables ignoring these candidates, with potential metadata loss.
Known semantic and provenance fields remain protected. Duplicate metadata includes differing_fields; protected_by_field counts protected rows by differing field. Nested paths are flattened (literal dots/backslashes escaped). An explicit field
list can always protect a field named id or choose another comparison.
An explicit `compare_fields=("source",)` or CLI `--compare-fields source`
compares only specified fields; `--compare-fields none` compares text only.
`--drop-conflicting-duplicates` explicitly allows dropping different metadata.
Exact normalized matches are indexed by SHA-256; metadata variants are retained
unless explicitly overridden. Near duplicates are a second, casefolded key
without punctuation/whitespace/invisibles: opt in to report-only grouping with
`--near-duplicates`. Split assigns the same near key to the same partition;
ratios are expected proportions, not exact quotas. Split reports actual ratios
and percentage-point deviations, warning when any deviation exceeds 3 points. The shared Python API is split_dataset(result, ratios, seed); Studio can download all three JSONL parts and report in one ZIP.

### Text changes and safety

Default normalization: NFC, horizontal whitespace and line ending normalization.
These are recorded in `changes` along with other applied transformations and
can each be disabled. Homoglyph repair, HTML stripping, and PII masking are off
by default. Without masking, each applied repair records the original and replacement; a
repair offset refers to the text after earlier transformation steps if enabled.
Repairs are atomic per word: if Latin letters would remain, no substitution is performed. Latin brands with Kyrgyz suffixes are preserved. Missing Kyrgyz special letters and foreign letters are warnings, not spell fixes.
Language tags ky/ru/kk/uz/en/other/uncertain and ky_score (null for uncertain) are heuristic scores, not
probabilities. Language filtering is experimental and keeps uncertain records
by default; --language-filter-strict (or the Studio checkbox) excludes them.
Language/length filters are explicit; exclusion reasons appear in the report.
PII masking covers emails, URLs/bare domains with common TLDs, local and
international phones, Luhn-valid cards, Kyrgyz PINs and AN/ID passports.
Patterns are not exhaustive and may be ambiguous; it is not anonymization.
**Masking defaults to clean export**. Recognized PII in other fields/keys is also masked recursively. Masking changes contain type and positions only (positions refer to text just before masking); other change snapshots are omitted in masking mode. Annotated output is refused unless --keep-original-pii / keep_original_pii=True is explicitly selected; the CLI warns and Studio displays a warning. The in-memory Python Result retains the original rows for local review. Always review exports before sharing: patterns cannot guarantee anonymization.

### Export

Core default is annotated unless mask_pii is enabled; in that case it is clean, for API/CLI/Studio.
- **annotated**: original fields and collision-safe metadata (`_tilkit`), including
  normalized text, flags, language, changes and duplicate information.
- **clean**: same original fields, selected text replaced by normalized text,
  no generated metadata. JSONL is compact.
- TXT: normalized text only; internal line breaks require CSV or JSONL.
- CSV annotated metadata is flattened, with semicolon-separated flag kinds.
  CSV BOM is enabled by default in Studio; CLI `--bom` opts in.
  Spreadsheet-safe escaping leaves signed numeric/space-only values unchanged.
- Legacy `normalized_only=True` / `--normalized-only` is supported for
  compatibility (annotated with replaced text and original in metadata);
  prefer the two new modes.

## Terminology collection — not a general language database

**2,489 CLDR terms** (country/territory names, currencies, languages, scripts,
months, weekdays and emoji labels) **+ 300 draft author terms** for AI/IT,
education and everyday topics, plus **8,693 unique displayed lexical records from Wiktionary via Kaikki** (4,603 English-edition and 4,090 Russian-edition records). **11,482 entries** total. The lexical records comprise **6,349 definitions, 1,250 form-of records, and 1,094 headword-equivalent glosses** (loanword_gloss is a mechanical label, not proof of borrowing). Eleven duplicate displayed senses were consolidated; original IDs and links retained as alternate_senses.
The Kaikki entries contain 6,747 distinct normalized Kyrgyz headwords across
both editions, not 8,693 unique words or aligned translations. Definitions are
marked separately; the missing-language field is blank, never generated.

- CLDR original rows and the 3 source XML snapshots are byte-for-byte unchanged.
- 376 technical symbol labels are classified in a local override layer and hidden
  from ordinary search; select category `symbol` to include them.
- Local wording overrides for Kyrgyzstan/Kyrgyz and KGS (кыргызский сом) are visible with original value
  and reason. Searches preserve original aliases, fold ё to е and remove U+0301 accents, support currency
  ISO codes, and limit one-character queries to exact/prefix matches. On equal
  search rank, curated records precede CLDR emoji annotations.
- Annotation labels (e.g. tongue/тил, boy/бала) are context-specific emoji names,
  not general senses or aligned translation corpus.
- Drafts are `draft_unreviewed` (AI-assisted author draft), not independently
  verified. Zero entries are marked human_verified. See
  [dictionary review](docs/dictionary-review.md).

CLDR data uses Unicode-3.0; the TilKit author draft is CC-BY-4.0; Kaikki/Wiktionary definitions and UD text use CC-BY-SA-4.0; code is MIT.
Licenses and provenance remain separate. See
[src/tilkit/resources/DATA_LICENSE.md](src/tilkit/resources/DATA_LICENSE.md).

## Imported corpora and review

The bundled `datasets/ud/` directory preserves original UD train/test text
and separately provides 1,158 train / 1,211 test candidates. Cross-split near-key overlap, token Jaccard ≥0.7 after digit masking, or normalized containment ≥25 characters is excluded; within-split near duplicates are also excluded. All 227 matched train/test pairs and 161 removed rows are logged. These are not
a fully verified training dataset. See
[beta 6 data review](docs/review-beta6.md) and [source manifest](docs/source-manifest-beta6.json).
Tatoeba TSVs lack author attribution; the Manas-UdS corpus is noncommercial.
Neither is included in the public project archive. The optional local converter
processes all six supplied files into separate directories without claiming
redistribution rights. See [Russian quickstart](docs/quickstart.md).

## Verification

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
# PowerShell: $env:PYTHONPATH = "src"; python -m unittest discover -s tests -v
node --check src/tilkit/static/app.js
# Optional developer-only browser test (Playwright + Google Chrome):
PYTHONPATH=src python scripts/browser_smoke.py
# Linux, disk-backed directory:
PYTHONPATH=src python scripts/benchmark_beta6.py --directory /path/to/benchmark --backend memory
PYTHONPATH=src python scripts/benchmark_beta6.py --directory /path/to/benchmark --backend sqlite
PYTHONPATH=src python scripts/eval_language_beta4.py
```

### Measured beta 6 performance

| Workload | Rows/s | Seconds | Peak RSS MiB | Goal |
|---|---:|---:|---:|---|
| UD recombined / RAM | 9,616 | 31.20 | 421.6 | ≥ 15,000 — NOT MET |
| UD recombined / SQLite | 7,317 | 41.00 | 108.1 | ≥ 8,000 — NOT MET |
| Repeated demo / RAM | 32,866 | 9.13 | 220.0 | not comparable |

Full clean CLI export, exact dedup and JSON report, 300,000 rows per run. Recombined workload concatenates two complete deterministic UD train-candidate sentences, 90,636,561 input bytes and 300,000 retained rows. Repeated demo workload has 24,755,890 input bytes and only 1,000 retained unique rows; it is not evidence of unique-data throughput. Linux, Python 3.12.16. Timing excludes fixture generation; peak RSS includes process memory. Explicit backend selection used. No claim that these speeds generalize to other computers. Both recombined throughput goals remain open.

See [verification](docs/verification.md) and [beta 6 review](docs/review-beta6.md).
Blind 300-sentence evaluation by two independent native reviewers, review of 100 draft entries by two humans, and manual Windows/phone Studio acceptance remain mandatory blockers for a stable release. See docs/release-checklist-beta6.md. Project repository: [RenaT0s-pixel/TilKit](https://github.com/RenaT0s-pixel/TilKit). Initiator: [Renat Gafurov](https://github.com/RenaT0s-pixel). No claim of user adoption or production readiness.
