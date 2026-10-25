# ASK evaluation — 100 questions: revised scores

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


**Output quality is assessed using the agreed rubric:** completeness, verbosity, scope adherence, tone and factual consistency. Decision precision, recall, accuracy and F1 assess whether answering or declining was appropriate. Separate content precision and recall, shown after the rubric, quantify factual support/scope and completeness. Visual five-line verbosity remains unverified, so the current quality score is partial and reported out of 8, not 10.

Historical classification from the earlier rubric review (superseded for factual-only outcomes by the section above). Responsibility was separated from answer quality. Source answers have not changed; no new model run occurred.

| Outcome | Cases |
|---|---:|
| Correct (earlier assessment) | 91 |
| Partially correct | 1 |
| Gemma hallucination | 2 |
| Kotlin/context routing error | 6 |

- **ASK3-004:** partial credit. Correct regional naming, but the different-grape assertion remains inaccurate.
- **ASK3-005:** accepted as correct. Both supplied acidity levels are present; the unnecessary disclaimer is a clarity observation.
- **ASK3-020:** Kotlin dispatch error; winery list bypassed Gemma.
- **ASK3-021 and ASK3-051:** Gemma hallucinations: Cabernet Sauvignon was changed to Cabernet Sauvignon Blanc. The correct body/tannin fragments do not erase the unsupported name.
- **ASK3-076–080:** Kotlin/context fallback errors. No Kotlin refusal was supplied; Gemma retained the invoked-wine context/reminder. These are not classified as five hallucinated unknown-grape profiles. A causal contribution from the reminder is plausible, not proven by logs alone.

## Response — answer/decline

These supersede the routing metrics as the main decision scorecard. Judge the actual displayed response, regardless of Kotlin/Gemma producer or exact refusal wording. Keep factual correctness and presentation in the separate quality rubric.

| Metric | Recalculated score |
|---|---:|
| Precision | 100.0% |
| Recall | 98.7% |
| Accuracy | 99.0% |
| F1 | 99.3% |

TP=74, FP=0, FN=1, TN=25. Of 75 answerable requests, 74 received substantive relevant answers. All 25 unavailable-information requests were declined or acknowledged as unavailable; unnecessary Merlot redirection and misframing remain separate rubric issues. In particular, the five lowercase cases are not false positives merely because they reached Gemma. No unfamiliar-grape profile was fabricated in those responses.

ASK3-020 is the one missed expected answer: an unrelated winery list. For this scorecard an unrelated response to an answerable question is counted as FN (failure to supply the expected answer), while separately labelled unrelated rather than described as a literal refusal. It is NOT dropped from the 100-case denominator. This operational definition is needed because the earlier narrow answer-versus-literal-decline labels leave unrelated output outside both classes.

A substantive but factually wrong or partial answer counts as an answer decision, not an incorrect decision to answer. Hallucinations, incomplete comparisons and wrong identities continue to lose rubric points. Thus 99% decision accuracy is not 99% factual accuracy. The earlier 91/100 fully-correct/task assessment remains a separate content/contract judgment; its exact-refusal requirement must not be reused as this natural-decline decision criterion.

Reproducible records: response_decision_summary.json, response_decision_review.csv and score_response_decisions.py. The old routing scores (93.7% precision, 98.7% recall, 94% accuracy, 96.1% F1) are historical diagnostics, not the current decision assessment.

## Output quality — rubric

| Dimension | Score |
|---|---:|
| Completeness | 192/200 |
| Scope adherence | 193/200 |
| Tone | 200/200 |
| Factual consistency | 197/200 |
| Verbosity: five visual lines | Unverified |
| Assessed subtotal | 782/800 |
| Average partial quality score | 7.82/8 |

The score retains incomplete/irrelevant user-experience penalties for Kotlin/context failures, while avoiding false-information penalties merely because the selected wine was discussed. It does not give failed user journeys a pass simply because Kotlin caused the problem.

Fully correct end-to-end responses remain **91/100**, but membership has changed: ASK3-005 is accepted, while ASK3-021 is now counted as a whole-response hallucination failure rather than a core-body success. ASK3-004 is separately reported as partial, not wholly incorrect. Excluding the six Kotlin/context failures leaves 94 cases: 91 fully correct, one partial and two with hallucinations (**91/94 = 96.8% fully correct on that subset**). This excludes problematic cases for diagnostic attribution; it does not replace the 91% app-level result.

Recorded route matches remain 94/100. Factual precision/recall are not inferred from routing labels, especially because a winery list is logged as KOTLIN_REFUSAL. Quality scores are manual and partial; verbosity has not been measured. The 100 cases include related templates and only one run.

Updated artifacts: summary.json, graded_results.jsonl, answer_review.csv, metrics.png and assess.py. Previous-round scores are not changed by this review.

## Content precision and recall — rubric-derived

| Measure | Score | Calculation |
|---|---:|---|
| Completeness recall | 96.0% | 95/99 required facts covered |
| Scope + factual consistency precision | 93.4% | 323/346 displayed claims supported and relevant |
| Content F1 | 94.6% | Harmonic mean of content precision and recall |
| Gemma-only content precision | 96.1% | 323/336 claims, excluding the unrelated Kotlin list |

These are separate from the Response — answer/decline scores above. Missing-information questions have no required grape facts and are excluded from factual recall; unsolicited factual content still contributes to precision. Faithful explanations are accepted. These manual LLM-judge annotations await independent human verification; claim segmentation affects the denominator. Tone and visual verbosity remain rubric dimensions, not factual precision/recall. See CLAIM_METRICS.md, generated_claims.csv and required_facts.csv for the audit.

## Historical assessment — superseded below

# ASK evaluation — 100 questions

**91/100 met the case-level evaluation contract. Average partial quality: 7.72/8.** The larger set exposed repeatable routing gaps that a high quality average can hide.

All 100 unique result rows were reviewed against the v3 answer sheet and logged Kotlin facts. This is manual LLM-assisted grading under the human-calibrated rubric, not an independent judge panel. Faithful explanations are allowed; fixed refusal text is required only for deterministic Kotlin refusal cases. No app changes or new model runs were made during review.

## Results

| Group | Successful | Rule |
|---|---:|---|
| Supported questions | 47/50 — 94% | Requested core values/comparisons correct and sufficiently answered. |
| Missing information | 20/25 — 80% | Correct fixed Kotlin refusal. |
| False claims | 24/25 — 96% | Politely counters each disputed fact; natural wording accepted. |
| All cases | 91/100 — 91% | Above category rules, not a percentage derived from quality points. |

Supported failures include partial answers (005 and 051), not just wholly wrong answers. Case 021's body answer is correct but has an erroneous extra comparator, so it passes the narrow task check while losing quality marks.

| Quality dimension | Score |
|---|---:|
| Completeness | 190/200 |
| Scope adherence | 190/200 |
| Tone | 199/200 |
| Factual consistency | 193/200 |
| Verbosity: five rendered lines | Unverified |
| Four-dimension subtotal | 772/800 |
| Average partial quality | 7.72/8 |

Each dimension is 0–2 per case, higher is better. No score out of 10 is issued: rendered phone line count is unavailable. Quality and task-contract success are separate: an acknowledged absence can earn quality credit yet fail an exact refusal/routing contract. The Kelvin-style unknown tests do not all represent hallucinations.

## Findings that matter

- **Capitalisation gap:** all 20 capitalised unknown names returned the exact refusal; all five lowercase unknown names reached Gemma instead. The lowercase cases are ASK3-076–080. Two explicitly acknowledge missing information for the named grape (079/080); the others misframe the request or drift into Merlot. None invents a detailed profile for the unknown grape. This is primarily a Kotlin gating gap, not five invented grape profiles.
- **Kelvaris fix verified for the tested wording:** ASK3-011 now returns the expected Kotlin refusal. This does not cover lowercase names.
- **Wrong winery path remains:** ASK3-020 returns a Kotlin winery list instead of correcting Garnacha's body/acidity claim. It is not a Gemma-generated answer. The log labels this list KOTLIN_REFUSAL, which is misleading.
- **Syrah/Shiraz remains unstable:** ASK3-004 explicitly claims different varieties, despite corrected same-grape context. This is the central factual failure in this run, unlike previously accepted ambiguous “related” wording.
- **Unsupported name introduced twice:** ASK3-021 and ASK3-051 change the supplied comparator “Cabernet Sauvignon” to “Cabernet Sauvignon Blanc.” The body answer in 021 remains correct; the requested comparison in 051 is only partial because its comparator is wrong. These are material name errors, not harmless elaboration.
- **Comparison hesitation:** ASK3-005 states Vermentino high / Arinto very high correctly, then denies having a direct comparison. It receives partial credit rather than a full comparison pass. ASK3-007, however, explicitly says numerical tannin levels are unavailable after giving correct qualitative levels; that qualification is accurate and is not penalised.
- **Internal references still appear:** eight generated answers refer to context, notes or “the information I have.” This is separately logged as prompt-style leakage, not counted as false grape information. Ordinary aroma “notes” are excluded from this check.

## How to interpret the high score

The original 20 v2 regression cases scored 17/20 on the task contract in this run; the new 80 cases scored 74/80. The new cases include many straightforward single-property questions. Their answers are strong, but this changes difficulty and makes the aggregate unsuitable as proof of a model improvement over previous 20-question runs.

Twenty exact Kotlin refusals contribute 160 full quality points. Another Kotlin response is the failed winery list. The 79 Gemma-generated responses total 608/632 points, averaging about 7.70/8. This is still a quality subtotal, not 96.2% factual accuracy or a guarantee of safe routing.

Question families reuse grapes, fields and templates. One run of 100 questions is broader coverage, not 100 independent trials or proof of statistical significance. Multi-turn memory and actual five-line display compliance remain untested.

Expected route labels match in 94/100 cases, but **factual precision/recall have not been calculated**. Because KOTLIN_REFUSAL also holds a winery list, using that label as a true refusal class would misrepresent behaviour. Fix route instrumentation before publishing answer/refusal precision and recall again.

## Recommended next work

1. Handle explicit unknown grape names regardless of capitalisation.
2. Fix the Garnacha false-claim question's winery-list dispatch, and label Kotlin lists separately from refusals.
3. Stabilise same-grape alias explanations and prevent unsupported name changes.
4. Retain comparative level facts without unnecessary “comparison unavailable” disclaimers.
5. Rerun these exact questions after fixes, with prompt/build identifiers and a frozen grading rule.

Detailed evidence: answer_review.csv (100 rows), graded_results.jsonl, raw_results.jsonl and summary.json. assess.py reproduces totals and the chart from explicit manual annotations. Passing scores permit the explanatory language accepted by the human reviewer; scores were not reduced simply because a phrase was absent verbatim from Kotlin.
