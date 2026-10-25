# Round 5: revised quality assessment

Updated after the user's review of ASK-04, ASK-08, ASK-09 and ASK-10. This report supersedes the earlier Round 5 assessment. Saved JSON, CSV, summary and chart have been regenerated. No responses, app code or model settings were changed.

| Dimension | Previous Round 5 | Revised Round 5 |
|---|---:|---:|
| Completeness | 36/40 | 38/40 |
| Verbosity: no more than five visual lines | Unverified | Unverified |
| Scope adherence | 33/40 | 38/40 |
| Friendly, respectful tone | 39/40 | 40/40 |
| Factual consistency | 36/40 | 38/40 |
| Assessed subtotal | 144/160 | 154/160 |
| Mean partial quality score | 7.20/8 | 7.70/8 |

Each assessed dimension is 0–2 per response, higher is better. No full score out of 10 is provided because actual rendered line count is unavailable. These are partial quality points, not accuracy percentages. Five Kotlin refusals are included; excluding them, the 15 Gemma-generated answers average 114/120 = 7.60/8.

## Applied revisions

- ASK-04 Shiraz/Syrah: final user determination awards 2/2 on completeness, scope, tone and factual consistency. Related wording is accepted alongside correct naming and sensory facts; no penalty remains. Round 4 still loses marks for explicitly asserting distinct varieties.
- ASK-08 Verdicchio: scope 1→2. “Complex taste experience” is accepted as descriptive wording rather than a substantive invented fact. Now 8/8 on assessed dimensions.
- ASK-09 Scheurebe: unchanged, already 8/8 on assessed dimensions. Its dry/sweet explanation is accepted as faithful rephrasing.
- ASK-10 Mourvèdre: scope 0→2. The explanation of breathing/flavour expression is accepted as plain-English explanation of “open up.” Now 8/8 on assessed dimensions.

Scope is therefore interpreted as allowing faithful explanatory language and descriptive phrasing. Penalise substantive unsupported claims that materially change or extend Kotlin's meaning, rather than every word or explanatory phrase absent verbatim from context. Directly wrong conclusions remain factual failures.

## Remaining issue

ASK-05 is still a critical factual failure: it says Vermentino has higher acidity than Arinto, reversing the supplied values (Arinto very high, Vermentino high). Completeness 0, scope 0, tone 2, factual consistency 0. The newly revised subtotal does not override this failure.

ASK-04 now receives full marks on all assessed dimensions, not a partial response or critical factual failure. No new binary semantic accuracy percentage is inferred from partial dimension points.

## Comparisons and provenance

Round 4 has now also been recalibrated: ASK-09 scope 1→2 and ASK-10 scope 0→2, accepting comparable general explanatory language as in Round 5. Its ASK-04 remains unchanged because it explicitly says distinct varieties, unlike Round 5’s ambiguous closely related wording. Round 4 now scores completeness 38/40, scope 38/40, tone 39/40, factual consistency 38/40: 153/160, mean 7.65/8. Round 5 is now 154/160, mean 7.70/8. Round 4 ASK-08 was already full scope. Rounds 1–3 have not been recalibrated under this clarification, so comparisons with their displayed prior scores are provisional. One small run per version is not evidence of a stable improvement.

All scoring remains manual. JSON cannot prove visual five-line compliance; sentence count is not a substitute. Source file remains preserved in ../bottle-ask-v1-round5/raw_results.jsonl. Round 1 source-transcription limitations and historical input defects are documented in previous reports. The updated all_rounds_review.csv contains 100 rows, with revised judgments for Rounds 4 and 5. assess.py reproduces the saved scores and chart from explicit annotations.
