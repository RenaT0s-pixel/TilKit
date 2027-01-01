# Verification — TilKit 0.1.0b6

Command: PYTHONPATH=src python -m unittest discover -s tests -v
Full output in test-beta6.log. 155 retained + 13 reconstructed audit tests.
CLDR integrity: sha256sum -c docs/upstream-beta2.sha256; all four hashes match.
JavaScript syntax: node --check src/tilkit/static/app.js.
The fixed, previously known 200-sentence language evaluation returned 98%
accuracy; 97% Kyrgyz recall and all 100 Kyrgyz retained with nonstrict filter.
The 15 locally authored Uzbek regression phrases were not classified ky.
UD exhaustive candidate cross-split check: zero matches under the specified
criteria. Full 227 exclusion pairs and 161 excluded records are bundled.

Chrome smoke: attempted, unavailable locally (Chrome distribution missing at
/opt/google/chrome/chrome). Local Chromium fallback attempted; wrapper exists
but actual /usr/lib/chromium/chromium binary missing. CI job added with
Playwright channel="chrome"; remote CI not executed here. HTTP Studio API and
download tests ran as part of unittest. No manual Windows/Edge/Chrome or phone
acceptance claim. No new independent human language or dictionary review.
See release-checklist-beta6.md, review-beta6.md and benchmark JSON files.

## Actual final unittest summary

```
----------------------------------------------------------------------
Ran 168 tests in 16.620s

OK
```

Wheel built offline using pip wheel --no-build-isolation --no-deps --no-index; installed offline in a separate target directory and imported 0.1.0b6, dictionary count 11482. Wheel CRC passed; METADATA includes expected SPDX and all 3 license-files, no Requires-Dist.

| Workload | Rows/s | Seconds | Peak RSS MiB | Goal |
|---|---:|---:|---:|---|
| UD recombined / RAM | 9,616 | 31.20 | 421.6 | ≥ 15,000 — NOT MET |
| UD recombined / SQLite | 7,317 | 41.00 | 108.1 | ≥ 8,000 — NOT MET |
| Repeated demo / RAM | 32,866 | 9.13 | 220.0 | not comparable |

Full clean CLI export, exact dedup and JSON report, 300,000 rows per run. Recombined workload concatenates two complete deterministic UD train-candidate sentences, 90,636,561 input bytes and 300,000 retained rows. Repeated demo workload has 24,755,890 input bytes and only 1,000 retained unique rows; it is not evidence of unique-data throughput. Linux, Python 3.12.16. Timing excludes fixture generation; peak RSS includes process memory. Explicit backend selection used. No claim that these speeds generalize to other computers. Both recombined throughput goals remain open.
