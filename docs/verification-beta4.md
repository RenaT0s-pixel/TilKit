# Verification — TilKit 0.1.0b4 (2027-01-01, Asia/Bishkek)

## Executed

Baseline beta 3: 115 tests, OK. Final beta 4 on Linux, Python 3.12.16:
```
PYTHONPATH=src python -m unittest discover -s tests -v
...
----------------------------------------------------------------------
Ran 146 tests in 3.394s

OK
```
All 115 old test cases remain (two expectations migrated; see
review-beta4.md); 31 new regression/HTTP tests. Full unabridged output in
[test-beta4.log](test-beta4.log).

- `node --check src/tilkit/static/app.js`: exit 0.
- `sha256sum -c docs/upstream-beta2.sha256`: all four checks OK
  (dictionary.csv and three upstream XML files).
- `python -m pip wheel --no-build-isolation --no-deps --no-index`: built
  tilkit-0.1.0b4-py3-none-any.whl. Installed into an isolated target; version
  0.1.0b4, 2,789 entries, Studio HTML present, no runtime dependencies.
- Core/API, CLI and HTTP integration tests exercised language filtering,
  duplicates, context repair, PII, exports, split, dictionary and validation.
- POSIX output permissions tested; see test-beta4.log.

## Language evaluation (executed)

`PYTHONPATH=src python scripts/eval_language_beta4.py`

| True language | Rows | Exact label | uncertain | Wrong other language |
|---|---:|---:|---:|---:|
| ky | 100 | 97 | 3 | 0 |
| ru | 50 | 50 | 0 | 0 |
| kk | 30 | 29 | 1 | 0 |
| en | 20 | 20 | 0 | 0 |
| All | 200 | 196 (98%) | 4 | 0 |

KY recall 97%; KY precision 100%; KY as RU 0% (target ≤3%).
Default KY filter preserves all 100 KY sentences and one KK uncertain
sentence; strict filter preserves 97 KY sentences. All six required everyday
sentences returned ky. See [language-eval-beta4.json](language-eval-beta4.json)
and [test-data provenance](../tests/data/README.md). 194 actual UD corpus
sentences and 6 issue examples; a separate authored smoke set is not part of
the headline evaluation. Development sample, not a blind or representative
evaluation. The filter remains explicitly experimental.

## Deduplication regression (executed)

| Case (drop_duplicates=True) | beta 3 output | beta 4 output | protected |
|---|---:|---:|---:|
| Салам → Привет / Здравствуйте | 1 | 2 | 1 |
| Same text, pos and neg labels | 1 | 2 | 1 |
| Five identical texts, IDs 0,1,1,2,3 | 4 | 1 | 0 |

The third case now produces identifier_collision for id (5 non-null values,
4 distinct, 1 duplicate occurrence). Explicit comparison options are unchanged.

## Scale measurements

`PYTHONPATH=src python scripts/benchmark_beta4.py --directory /disk/path --rows 300000`

Linux, Python 3.12.16, synthetic UTF-8 compact JSONL with distinct IDs, 1,000
repeated text groups, same source. Full CLI clean command, drop_duplicates,
clean export and complete JSON report included in elapsed processing time;
fixture generation excluded from the timer. Peak RSS via resource.getrusage.

| Rows | Input bytes | Backend | Seconds | Rows/s | Peak RSS | Output |
|---:|---:|---|---:|---:|---:|---:|
| 300,000 | 24,755,890 | memory | 8.148 | 36,818 | 219.3 MiB (224,520 KiB) | 1,000 |
| 1,000,000 | 82,778,890 | sqlite | 56.986 | 17,548 | 35.5 MiB (36,352 KiB) | 1,000 |

300k target ≥20k rows/s met on this workload; 299,000 duplicates removed,
0 invalid, 0 protected. 1m: 999,000 removed, 0 invalid, 0 protected, 1,000
groups. Million-row run preceded minor subsequent identifier-name protection
and output-permission refinements; the 300k run was repeated on final code.
See benchmark-beta4-{300k,million}.json and corresponding -measurement.json.
Repeated text benefits from caching; no guarantee of the same rates on unique,
long or heavily annotated data. The 32 MiB / 300k eligibility threshold for
memory mode is not a mathematical upper bound on Python allocation/RSS.
Disk mode is slower, but handles large inputs without materializing all
records in RAM. SQLite and reports need free disk space.

Previous beta 3 benchmark and 9 MB clean-export measurement retained as
historical files; they are not new beta 4 measurements.

## Not verified / limitations

- Browser smoke attempt actually ran and failed before opening the browser:
  Playwright Chromium headless executable absent. JavaScript syntax and
  Studio HTTP tests passed, but no visual or real browser interaction check.
- Windows/macOS launch, Excel real application behavior and permissions on
  non-POSIX systems not tested. BOM/CP1251/CSV byte-level tests run on Linux.
- Kyrgyz heuristics and ambiguous letter suggestions require independent
  native-speaker review; scores are not calibrated confidence. Even a
  non-strict filter can remove misclassified confident predictions; review
  first, keep original data.
- PII uses patterns, not exhaustive recognition, and has ambiguous cases.
  Annotated export keeps originals; clean export masks only the selected text
  field. Reports/other fields require privacy review before sharing.
- 300 dictionary terms are AI-assisted unreviewed drafts, not human_verified.
  The CLDR source rows are labels, not a general dictionary. Local terminology
  overrides remain separate.
- No GitHub publication or remote CI run.
