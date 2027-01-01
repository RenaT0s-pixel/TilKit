# Verification — TilKit 0.1.0b5 (2027-01-01, Asia/Bishkek)

Linux, Python 3.12.16. Executed:
```
PYTHONPATH=src python -m unittest discover -s tests -v
...
----------------------------------------------------------------------
Ran 155 tests in 6.157s

OK
```
Full log: test-beta5.log. All 146 old test cases retained, nine new.
Existing tests updated where beta5 changes the dictionary count/licensing
or requires explicit opt-in for unknown identifier inference. In particular,
arbitrary numeric/UUID IDs require infer_identifier_fields=true, and uppercase
unseparated USERID is protected by default. No CLDR data changed.
- node --check src/tilkit/static/app.js: exit 0.
- sha256sum -c docs/upstream-beta2.sha256: 4/4 OK.
- Built wheel tilkit-0.1.0b5-py3-none-any.whl with --no-build-isolation
  --no-deps --no-index, installed separately and imported version 0.1.0b5,
  11,493 dictionary entries, no runtime dependencies.
- Standard-library Studio HTTP search and API tests pass, including new
  definitions and ID candidate retention. CLI dictionary info and audit
  executed on full UD test: 1,222 processed, 0 invalid, 0 removed,
  16 flagged rows, 4 normalization changes (recorded in metadata).
- Re-ran beta4 200-example development-set regression: 98% overall,
  97/100 ky, 0 KY→RU. No change to classifier in beta5; this is not an
  independent blind evaluation.
- Import converter ran on all six uploaded files, validating file types,
  IDs, row counts, SHA256 and Manas official MD5. No external source text
  fabricated or fetched in place of supplied files.
- Real-data audit ran over all 124,604 literary lines and all UD and Tatoeba
  rows, no deletions by language. Detailed results: audit-real-beta5.json.
- 88 cross-split exact text keys found. Candidate splits 1,207 / 1,211;
  112 source rows excluded from candidates with explicit reasons; original
  source splits remain intact. No near_key overlap in candidates.
- No new benchmark comparable to beta4 speed test. Historical verification
  retained in verification-beta4.md; previous results do not certify
  beta5 performance.

Not verified: native Windows/macOS browser launch, actual UI interaction
in a browser, independent native-language/sense alignment review.
No claim of complete PII anonymization or public GitHub release. Tatoeba
attribution and Manas noncommercial constraints require separate handling.
See review-beta5.md for exact source counts, license separation and findings.
