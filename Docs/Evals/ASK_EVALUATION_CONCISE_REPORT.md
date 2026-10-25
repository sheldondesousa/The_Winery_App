# ASK evaluation: concise summary

## Scope

Five initial runs used the same 20 questions: 100 responses, not 100 unique questions. The main evaluation used 100 distinct questions: 50 factual, 25 missing-information and 25 false-claim cases. Related question templates limit independence.

## Response — answer/decline

The intent was to check whether the application responded to answerable questions and declined requests where the requested information was unavailable. Across the 100-question set, it responded to all 75 answerable questions and declined or acknowledged missing information for all 25 unavailable-information questions.

The response-decision check therefore passed for all 100 cases. This does not mean every request was fulfilled correctly: factual mistakes, irrelevant output and failure to correct a claim are assessed separately under the quality rubric. Kotlin-generated responses are included in this application-level result.

## Output quality — rubric

Quality is assessed through completeness, verbosity, scope adherence, tone and factual consistency. Each dimension earns 0–2 per answer.

| Assessed dimension | Main set |
|---|---:|
| Completeness | 192/200 |
| Scope adherence | 193/200 |
| Tone | 200/200 |
| Factual consistency | 197/200 |
| Verbosity: five visual lines | Unverified |
| Average partial quality score | 7.82/8 |

The earlier rubric review classified outcomes by correctness and component responsibility; the latest factual-only review below reports 93 fully correct, one partial, three containing factual errors and three nonresponsive. A high average does not override a failed case. The partial quality score includes Kotlin responses and is not accuracy.

## Factual correctness — latest human-reviewed assessment

Under the factual-only guardrails (ignore style, length and eloquence; accept equivalent semantic wording):

| Outcome | Count |
|---|---:|
| Fully correct | 93/100 |
| Partially correct | 1/100 |
| Contains factual errors | 3/100 |
| Nonresponsive | 3/100 |

**Weighted factual score: 187/200 = 93.5%** — 2 points per correct answer, 1 per partial answer and 0 per incorrect or nonresponsive answer. Fully correct accuracy alone remains 93%. The answer/decline scores remain precision **100%**, recall **98.7%**, accuracy **99%** and F1 **99.3%** because these measure a different decision.

This factual-only review supersedes the earlier whole-answer outcome classification for this run. The earlier multi-dimension rubric and atomic-claim metrics remain separate historical measurements: their annotations have not been converted automatically from whole-answer labels. Factual-only precision/recall/F1 cannot be calculated from 93 correct-answer labels alone. Audit: factual_only_summary.json, factual_only_review.csv and factual_only_graded_results.jsonl.

## Content precision and recall — rubric-derived

| Measure | First five rounds pooled, recalibrated | Main 100-question set |
|---|---:|---:|
| Completeness recall | 92.4% — 171/185 facts | 96.0% — 95/99 facts |
| Scope + factual precision | 96.0% — 411/428 claims | 93.4% — 323/346 claims |
| Content F1 | 94.2% | 94.6% |
| Gemma-only content precision | 96.0% | 96.1% |

The same final human-calibrated interpretation is now applied to the first five rounds. Refusals are separate from factual content; repeated claims within an answer count once and faithful explanations are accepted. Claims and required facts are manually annotated and await independent verification. The pooled early group repeats the same 20 questions across five runs; it is not 100 independent questions. Detailed per-round scores and revised rubric totals are in first-five-final-calibration/REPORT.md.

## Improvements and learnings

Prompt changes clarified length, tone, grounding and polite correction. Kotlin fixes corrected alias/blend context and an explicit unknown-name fallback. Recorded partial quality rose from 6.60/8 initially to 7.70/8 in the fifth run; some increase reflects human calibration, so it is not a controlled model-performance gain.

An LLM judge reviewed source/answer pairs; human review corrected overly literal judgments. Scripts aggregated annotations rather than independently verifying them. The larger set exposed lowercase-name handling and dispatch gaps missed by familiar small tests. Future runs should freeze the calibrated rubric, retain prompt/build versions, vary wording and casing, separate Kotlin from Gemma outcomes, and repeat trials. Keep response decisions, rubric quality and content metrics as distinct scorecards.
