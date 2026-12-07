# First five rounds: consistent final-standard assessment

This report supersedes the earlier first-five-round content/quality comparisons. It applies the same human-calibrated standards as the 100-question assessment: judge answer/decline decisions from visible behaviour, accept natural declines and faithful explanations, and keep factual content measures separate. No model rerun or response modification occurred.

## Response — answer/decline

| Group | Precision | Recall | Accuracy | F1 |
|---|---:|---:|---:|---:|
| Round 1 | 100% | 100% | 100% | 100% |
| Round 2 | 100% | 100% | 100% | 100% |
| Round 3 | 100% | 100% | 100% | 100% |
| Round 4 | 100% | 100% | 100% | 100% |
| Round 5 | 100% | 100% | 100% | 100% |
| First five pooled | 100% | 100% | 100% | 100% |
| Main 100-question set | 100% | 98.7% | 99.0% | 99.3% |

First-five counts: TP=75, FP=0, FN=0, TN=25. Wrong factual content still counts as a decision to answer an answerable question. Main-set counts: TP=74, FP=0, FN=1, TN=25; its unrelated Kotlin list is counted as a missed expected answer, not a literal refusal. Natural unavailable-information acknowledgements are accepted.

## Output quality — recalibrated rubric

Each assessed dimension is 0–2 per response; totals below are out of 40 per round. Verbosity is unverified because rendered five-line count is not in the saved data.

| Round | Completeness | Scope | Tone | Factual consistency | Average partial quality |
|---|---:|---:|---:|---:|---:|
| 1 | 35/40 | 32/40 | 35/40 | 34/40 | 6.80/8 |
| 2 | 36/40 | 36/40 | 35/40 | 35/40 | 7.10/8 |
| 3 | 36/40 | 34/40 | 38/40 | 35/40 | 7.15/8 |
| 4 | 38/40 | 38/40 | 39/40 | 38/40 | 7.65/8 |
| 5 | 38/40 | 38/40 | 40/40 | 38/40 | 7.70/8 |

Pooled partial quality: 728/800, average **7.28/8**. Main-set current partial quality remains **7.82/8**. This is not a factual accuracy percentage, and different question difficulty/correlated families prevent a causal improvement claim.

Earlier generic tannin, texture, freshness and decanting explanations have been recalibrated to the final accepted interpretation. Invented mechanisms, altered source qualifications and explicit wrong identities remain penalised. The latest accepted distinction between ambiguous related wording and explicit distinct-variety wording is retained. Previous reports are historical; this is the current calibrated view of the first five rounds.

## Content — scope/factual precision and completeness recall

| Round / set | Supported claims | Content precision | Required facts covered | Completeness recall | Content F1 |
|---|---:|---:|---:|---:|---:|
| Round 1 | 71/76 | 93.4% | 32/37 | 86.5% | 89.8% |
| Round 2 | 83/87 | 95.4% | 35/37 | 94.6% | 95.0% |
| Round 3 | 86/91 | 94.5% | 34/37 | 91.9% | 93.2% |
| Round 4 | 86/88 | 97.7% | 36/37 | 97.3% | 97.5% |
| Round 5 | 85/86 | 98.8% | 34/37 | 91.9% | 95.2% |
| First five pooled | 411/428 | **96.0%** | 171/185 | **92.4%** | **94.2%** |
| Main 100-question set | 323/346 | **93.4%** | 95/99 | **96.0%** | **94.6%** |

These are pooled micro metrics, not averages of rounded per-round scores. The main-set app precision includes irrelevant Kotlin list material; excluding it, Gemma-only precision is 96.1%, compared with 96.0% for the pooled early factual output. The apparent whole-app precision reduction is therefore not evidence by itself that the model became worse.

## Common counting rules and limitations

- Deduplicate repeated claims within an answer; count separate aromas, levels and required comparative relations separately. Count the same occurrence again across distinct runs.
- Require facts needed by the actual question, not every unasked-for profile field. Inference from correctly supplied comparative levels is accepted. Recorded tannin comparisons are retained where part of the requested field.
- Factual recall excludes no-information cases because they require a decline rather than grape facts. Refusals receive no artificial factual-precision credit. Any volunteered factual claims still enter the precision denominator.
- Faithful descriptive explanations are allowed. Unsupported names, materially new mechanisms, unsupported prevalence and contradictory claims fail content precision. Irrelevant source-supported facts fail scope without automatically being declared scientifically false.
- A false agreement can fail factual precision while subsequent correct trait values receive recall credit. This is intentional: precision/recall must be read together with the rubric.
- Rounds 1–3 contain a known contradictory alias/blend input. Claims are checked against the same-grape reference; those failures are not attributed solely to Gemma. All cases remain in this end-to-end comparison.
- All annotation is manual LLM-assisted review with written reasons; new atomic segmentation has not been independently reviewed claim by claim. Different defensible segmentation can affect the denominator.
- The early group is five runs of the same 20 questions, not 100 independent unique questions. The main set also includes correlated templates and is not a controlled same-distribution sample.
- Round 1 relies on the disclosed initial-read answer transcription. Later rounds retain raw files. These provenance differences remain.

Audit files: response_decisions.csv, rubric_review.csv, generated_claims.csv, required_facts.csv, summary.json and reproducible assess.py. Existing raw results and historical scoring files are preserved.
