# UD Kyrgyz-KTMU — data license and preparation

Original: https://github.com/UniversalDependencies/UD_Kyrgyz-KTMU
Contributors: İbrahim Benli and UD Kyrgyz-KTMU contributors;
acknowledgment Assoc.Prof.Dr. Bakyt Sharshembaev.
License: CC BY-SA 4.0, https://creativecommons.org/licenses/by-sa/4.0/legalcode
The original archive includes LICENSE.txt; this derivative preserves original
sentence text, source paths, IDs and original split. 1,308 train and 1,222
test sentences are present (actual counts; some comment lines omit a space
after "="). The original README count of 2,460 differs from these files.

- train.jsonl / test.jsonl: source texts extracted, no rows dropped.
- train-candidate.jsonl / test-candidate.jsonl: separate deduplicated candidate
  datasets using TilKit near_key, token Jaccard ≥0.7 with numeric spans replaced by <NUM>, and normalized containment of at least 25 characters across splits. Every excluded ID/reason recorded in
  candidate-exclusions.jsonl (source originals remain in the archive).
- 227 cross-split matched pairs are listed in cross-split-excluded-pairs.jsonl. Candidate train excludes 142 rows overlapping test and 8 within-train near duplicates; candidate test excludes 11 within-test near duplicates. Candidate 1,158 train / 1,211 test.
- Original CoNLL-U annotations remain in the user's upstream archive; this
  release extracts sentence text, not token/grammar annotations.
- No claim of semantic disjointness, authorization for every underlying
  third-party text, independent human quality review, or training readiness.
  Prior beta4 evaluation includes UD test texts. Do not train on test data.

MIT applies to code, not the corpus. Retain licenses and attribution on reuse.
