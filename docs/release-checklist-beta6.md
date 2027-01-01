# Mandatory human release gates — OPEN
Beta 6 is a local release candidate, NOT a certified or stable release.
None of these human tasks has been completed. Do not mark human_verified or
publish a stable release until they are actually completed.

## 1. Independent blind language evaluation
- [ ] Recruit two native reviewers who did not develop TilKit. Cover all five languages; recruit additional native speakers if needed.
- [ ] Collect 300 new short, conversational and slang-containing sentences, with permission/license and no test leakage; e.g. 60 per language ky/ru/kk/uz/en, mixed or uncertain separately documented.
- [ ] Label independently, without model output; resolve disagreements after recording both initial labels.
- [ ] Freeze a JSONL evaluation file and SHA256 before benchmarking; record per-class recall/confusion, KY wrongly removed by default/strict, and disagreement.
- [ ] Do not tune on the final blind set; if changed, use a fresh holdout.

Template fields: id, text, source, license, reviewer_1_label, reviewer_2_label,
adjudicated_label, notes. Never include private data.

## 2. Manual Studio acceptance
- [ ] Windows Edge, Windows Chrome: extract ZIP, double-click start_windows.bat, check port, upload UTF-8/CP1251 CSV, test clean/annotated, masks/reports, split, dictionaries, all three locales.
- [ ] Actual phone: responsive layout, paste, process, export, locale switching; use a safe local test setup (do not expose the loopback-only server publicly).
- [ ] Record OS/browser versions, date, result, screenshots, issue IDs.

## 3. Human dictionary review
- [ ] Select 100 distinct author-draft terms. Two independent qualified speakers review KY, RU, EN, meaning, spelling and usage; resolve disagreement.
- [ ] Record reviewer IDs, dates, both decisions and evidence in a separate review file.
- [ ] Only then update approved local draft entries to human_verified. Do not edit CLDR.
- [ ] Leave all other entries unchanged in their unreviewed state.

See dictionary-review.md for the review template. These checkboxes are not a statement of completion.
