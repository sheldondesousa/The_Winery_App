# Bottle-detail ASK — 18 October run, Gemma-only evaluation

Source: `bottle-ask-v3-1792336364299.jsonl`. The six disputed whole-answer scores below were supplied by the human reviewer. The remaining whole-answer and individual-claim judgments are assistant assessments, not independently human-audited.

## Main 100-question results

Only the 75 Gemma-generated answers are scored. The 25 direct Kotlin missing-information replies are excluded from Gemma's successes and failures; all match the expected refusal. No unrelated winery dispatch or lowercase unknown-subject fallback was identified in this execution.

| Measure | Result |
|---|---:|
| Full Credit Answers (2/2) | **94.7% (71/75)** |
| Full + Partial Correct Answers | **96.7% (145/150 points)** |
| Claim Precision<br>(Supported and relevant factual claims ÷ Total factual claims made by Gemma) | **98.8% (343/347)** |
| Claim Recall<br>(Required factual claims correctly covered by Gemma ÷ Total required factual claims available in Kotlin’s supplied information) | **96.9% (95/98)** |
| Claim F1<br>(2 × Claim Precision × Claim Recall ÷ (Claim Precision + Claim Recall)) | **97.9%** |

Full Credit counts only answers earning 2/2, with no substantive unsupported/incorrect claims or missing required facts. Full + Partial is the weighted points percentage: 2 = correct, 1 = partially correct, 0 = incorrect/nonresponsive. There are 71 full-credit answers, three partial answers and one zero-credit answer: (71 × 2 + 3 × 1)/150 = 145/150.

## Human review — six disputed answers

| Case | Final score | Judgment |
|---|---:|---|
| ASK3-004 | 1/2 | Partial credit, as assigned by the user. The same-grape identity error remains an unsupported claim and a missed required fact. |
| ASK3-005 | 0/2 | Incorrect acidity comparison. Arinto's very high value is correctly stated and retains individual-claim credit, but Vermentino is wrongly raised to very high and the higher-acidity distinction is missed. |
| ASK3-007 | 2/2 | Correct tannin comparison and explanation accepted. Following the full-credit judgment, the exact-level qualification is not penalised as a claim error. |
| ASK3-021 | 1/2 | Correct requested Merlot body; unsupported “Blanc” addition remains penalised. |
| ASK3-036 | 1/2 | Correct requested Merlot acidity; unsupported “Blanc” addition remains penalised. |
| ASK3-056 | 2/2 | Firm/velvety tannin description accepted as sufficient. The Cabernet Sauvignon comparison is optional, not a missed required fact. |

Claim reconciliation interprets the full-credit ratings for 007 and 056 as acceptance of 007's qualification and sufficient requested coverage in 056. These interpretations are explicit so they can be corrected independently of the whole-answer scores. They remove one prior unsupported-claim penalty (007) and one optional required-fact item (056). Merely changing a whole-answer score does not automatically change all claims: 004's identity claim still fails, and 005's correct Arinto value still earns credit.

## Claim precision and recall

Four unsupported claims remain: the connected different-grape/style assertion in 004, Vermentino's very-high acidity in 005, and the two altered “Cabernet Sauvignon Blanc” comparisons in 021/036. These are Gemma errors; the correct identities/values/names were present in Kotlin's supplied material.

Three required facts were not correctly supplied: same-grape identity (004), Vermentino's high acidity (005), and Arinto being higher than Vermentino (005). The 056 comparison is removed from the denominator, rather than counted as supplied. Required facts therefore total 98, of which 95 are covered. Regional naming in 004 was not a separate item in the historical minimal-fact inventory; that convention is preserved.

The inventory deduplicates repeated claims within an answer, separates aroma/trait facts, and counts a connected identity/style contrast as one relational claim. Faithful explanations retain credit under the calibrated rubric. Precision depends on manual segmentation; all entries are retained in `claims.csv` and `required_facts.csv`.

## Five-dimension rubric

| Dimension | Points |
|---|---:|
| Completeness | 147/150 |
| Verbosity | 150/150 |
| Scope adherence | 148/150 |
| Friendly, respectful tone | 150/150 |
| Factual consistency | 145/150 |
| Total | **740/750 — 9.87/10** |

The human scores above are whole-answer ratings. The dimension ratings are assistant judgments aligned to the resulting calibration; they are not five separate human ratings per answer. Correct Arinto content does not rescue the whole comparison in 005; the scoring dimensions remain distinct from answer-level success. Whole-answer totals and dimensional totals are not interchangeable.

The longest answer has four counted sentence spans. All pass the historical five-sentence criterion and would pass the later six-sentence limit. Some answers still mention notes, profiles or context; sentence compliance does not establish clean style or absence of repetition.

## Comparison boundaries

The earlier Gemma-only baseline had 74 eligible answers because Kotlin directly generated the unrelated 020 winery list; this run has 75 because 020 now reaches Gemma and is correctly answered. The earlier baseline scorecard predates the current claim-coverage calibration for 056, so its saved precision/recall table should not be treated as a fully recalibrated comparison. Human ratings from one execution are not copied onto changed outputs from another execution.

## Timing and prompt version

Mean complete-response time for Gemma is **3.63 seconds**, median **3.59 seconds**, maximum **5.86 seconds**. Time to first word was not recorded. This file predates the later summary/no-repetition instruction and six-sentence prompt edits; no claim about their effectiveness is made. Logged prompt fingerprint: `96f077a53ef0a566022877098a898969c6011cb55c2a32b08e9832054046f8ea`.

## Evidence

`raw_results.jsonl` preserves the uploaded execution; `answer_review.csv` records Gemma answers and scores; `claims.csv` and `required_facts.csv` contain claim judgments; `summary.json` contains totals; `evaluate.py` reproduces aggregation from the explicit annotations. Historical app-level and previous-run files are preserved separately.
