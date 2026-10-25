# Broad grape-profile evaluation — three completed runs

The updated Syrah/Shiraz source sentence was included before all three final runs: “Syrah and Shiraz are the exact same grape variety.” It is verified in the recorded model input for that grape in each pass.

## Test design

**100 unique questions, repeated three times: 300 recorded responses.** Each pass keeps the 50 factual : 25 false-claim : 25 missing-information split. All 75 answerable cases have reference answers in the bundled grape-profile data. The set spans all 67 canonical varieties; two alias duplicate rows are not counted as extra grapes. Factual questions vary across full descriptions, acidity comparisons, body, acidity, tannins, aromas, ageing, origins and summary character.

Fresh conversation per question, fresh model engine per pass, same frozen data/prompt and order. Keys are not sent to Gemma. Three passes are repeat executions, not 300 distinct questions or proof of statistical significance.

## Completed runs

| Run | Questions saved | Raw Gemma answers | Direct Kotlin replies | Mean first-word callback | Mean total response time |
|---|---:|---:|---:|---:|---:|
| 1 | 100/100 | 72 | 28 | 0.47 s | 5.15 s |
| 2 | 100/100 | 72 | 28 | 0.48 s | 5.41 s |
| 3 | 100/100 | 72 | 28 | 0.52 s | 6.71 s |

Total: **216 raw Gemma answers**, **84 direct Kotlin replies**. Gemma actually handled 64 distinct selected grape varieties; the remaining selected-grape cases were intercepted by Kotlin.

First-word timing starts after selected-bottle warm-up and ends when the first model text callback contains a letter/digit. It measures first model text delivery, not a screen-render timestamp. Total response time includes lookups, generation, retries and output checking, but excludes earlier engine preparation and warm-up. For direct Kotlin replies, model first-word timing is null.

## Kotlin attribution — excluded from model mistakes

- Unknown-name checks: **75/75** exact expected replies across the three runs. These earn no Gemma success credit because Kotlin handled them.
- Answerable questions intercepted before Gemma: **9** across the three runs. Carignan (ASK4-015), Müller-Thurgau (ASK4-049), and Kerner (ASK4-064) were each diverted to winery-location replies. Exclude them from Gemma denominators.
- Generated model answers subsequently replaced by the app: **18** across three runs. Judge the logged `gemma_answer` for Gemma quality; treat `actual_answer` and `output_source` as separate application behavior.

The output checker sometimes flags a word such as “best” against only the short reminder/question, even when that word is supported in earlier grape facts. The raw and displayed answers preserve evidence of this. No answering rules were changed during the final batch. See ATTRIBUTION_NOTES.md. The legacy route/source labels call all direct lookup outputs refusals; `lookup_outcome=DIRECT_REPLY` distinguishes the winery-location replies.

## Quality evaluation

Assistant semantic grading is complete and human calibration is pending. See [EVALUATION_REPORT.md](EVALUATION_REPORT.md) for the current scores and [GRADED_RESULTS.json](GRADED_RESULTS.json) for the canonical annotations. The dashboard uses that same score source. Execution checks and route matches do not establish factual correctness.

## Reproducibility and evidence

- Frozen dataset fingerprint: `2e7b5d29e2d968f63bfb2aee79db458b4d7d8c8194a6e8136d0ef3827c1cd707`.
- Frozen prompt fingerprint: `487e2e25daa165234c9e33d2a55b3c4f05f03850c578749cdde5f73f396e9906`.
- Frozen knowledge fingerprint: `e7b07adb40ee2003240412bf0a4b8f488effe9f5a0ef5fd2f2a5c85f89151a9d`.
- FROZEN_DATASET.json and FROZEN_PROMPT.txt capture the evaluated references and instructions.
- results/bottle-ask-v4-batch-1792351768224/ holds three separate run JSONL files, combined.jsonl (300 rows), and the COMPLETE manifest.
- EXECUTION_SUMMARY.json holds verified counts and measured timings.
- REVIEW_PACKET.csv is the ungraded model-only review packet.
- Exact raw-answer agreement: 71/72 eligible questions had identical final model text across all three passes. This indicates high repeatability under this runtime configuration, not three independent samples of unrestricted model variability.
- Two earlier cancelled partial batches are diagnostic records and are excluded from the three completed replicates.
- Focused dataset checks: 24 tests passed; the debug build succeeded. Installations used adb install -r, preserving existing model and saved app data. No connected instrumented-test task or app-data clearing was run.
