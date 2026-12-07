# Bottle-detail ASK — Gemma evaluation report

## Model Performance Summary

**Current scores: 18 October run, after the six disputed answers were reviewed by the user.** Of 100 cases, 75 produced Gemma answers. The 25 direct Kotlin refusals are excluded from Gemma scoring; all matched the expected missing-information response. No unrelated winery dispatch or lowercase-subject fallback was identified in this run. Historical results below are labelled separately.

| Measure | Gemma-only result |
|---|---:|
| Full Credit Answers (2/2) | **94.7% (71/75)** |
| Full + Partial Correct Answers | **96.7% (145/150 points)** |
| **Claim precision**<br>(Supported and relevant factual claims ÷ Total factual claims made by Gemma) | **98.8% (343/347)** |
| **Claim recall**<br>(Factual claims correctly covered by Gemma ÷ Total required factual claims surfaced by Kotlin) | **96.9% (95/98)** |
| **Claim F1**<br>(2 × Claim Precision × Claim Recall ÷ (Claim Precision + Claim Recall)) | **97.9%** |

These values use the same annotations and calculations as `bottle-ask-v3-2026-10-18-gemma/summary.json` and its `REPORT.md`. Human full-credit ratings for 007 and 056 are reconciled by accepting 007's exact-level qualification and treating 056's Cabernet comparison as optional. Remaining claim annotations retain assistant judgments; this is not a complete independent human claim audit.

## Plan and execution

We began with 20 cases covering factual questions, unavailable information and false claims. Five device runs supported prompt and code iteration. A reworded set tested sensitivity to phrasing, followed by a main **100-question evaluation: 50 factual, 25 unavailable-information and 25 false-claim cases**.

The debug runner uses the production bottle-detail ASK path, including initial wine facts, warm-up, lookups and follow-up reminders. Each case starts a fresh synthetic-bottle conversation. Answer keys are not given to Gemma. Logs retain displayed answers, Kotlin context, routes and timing. I initiated device runs; data-preserving installations retained the model and saved data.

The evaluation was conducted in two phases. Phase one assessed whether the supplied context justified answering or declining the request and whether Gemma deviated. Phase two used a rubric to assess response quality against the context provided by Kotlin. An unrelated response containing unsupported / unrequested facts, was treated as a failure to provide the expected answer and was penalised in the relevant assessment.

## Phase 1 Response — answer/decline (historical application measure)

Across the 100-question set, it responded to all 75 answerable questions and declined or acknowledged missing information for all 25 unavailable-information questions.

The response-decision check therefore passed for all 100 cases. This does not mean every request was fulfilled correctly: factual mistakes, irrelevant output and failure to correct a claim are assessed separately under the quality rubric. Kotlin-generated responses are included in this application-level result.

## Assessment rubric

Responses were assessed against the context supplied by Kotlin using five dimensions, each scored from **0 to 2**: **2** meets the requirement, **1** partly meets it, and **0** fails it.

| Dimension | What was assessed |
|---|---|
| Completeness | Whether the answer covered the relevant facts needed to address the question or correct the disputed claim. |
| Verbosity | Whether the response stayed within six sentences, identified using the agreed sentence-boundary regex. This check awards 2 points for compliance and 0 for exceeding the limit. |
| Scope adherence | Whether factual content stayed within Kotlin's supplied meaning. Faithful explanations were accepted; substantive unsupported additions were penalised. |
| Tone | Whether the response was friendly and respectful aligned with persona, including appropriate disagreement with false claims. |
| Factual consistency | Whether the response agreed with Kotlin's facts without contradictions or invented names, values or details. |

The total provides a quality score out of **10 per response**. It does not override an individual factual or task failure. Separately, a factual-only review ignored style, length and eloquence, accepted equivalent semantic meaning, and classified each answer as correct, partially correct, factually incorrect or nonresponsive. The factual-only review uses the same 0–1–2 scale: 2 points for a correct answer, 1 for a partially correct answer, and 0 for an incorrect or nonresponsive answer. This is a separate whole-answer assessment, rather than another rubric dimension.

## Whole-answer result — current Gemma evaluation

| Outcome | Current Gemma subset |
|---|---:|
| Full Credit Answers (2/2) | 71 |
| Partial credit (1/2) | 3 |
| Incorrect/nonresponsive (0/2) | 1 |
| Full + Partial Correct Answers | **145/150 points — 96.7%** |

The user's ratings are 004=1, 005=0, 007=2, 021=1, 036=1 and 056=2. The other 69 Gemma answers retain the assistant's full-credit ratings. Whole-answer scoring combines correctness and required coverage; factual consistency alone is a narrower rubric dimension.

### Error attribution — current run

004 retains the same-grape identity error, 005 gives the wrong Vermentino value and comparison, and 021/036 append unsupported “Blanc.” These are Gemma errors: Kotlin supplied the necessary correct information. The 25 direct Kotlin refusals are excluded. The older 020 winery dispatch and 076–080 context fallback are historical integration issues, not penalties in this run's Gemma score.

## Output quality — current rubric

| Dimension | Current Gemma score |
|---|---:|
| Completeness | 147/150 |
| Scope adherence | 148/150 |
| Friendly, respectful tone | 150/150 |
| Factual consistency | 145/150 |
| Verbosity | 150/150 |
| Total | **740/750 — 9.87/10** |

Dimension scores are assistant judgments aligned to the human whole-answer calibration, not five separate human ratings per answer. The longest answer has four counted sentence spans, passing both the historical five-sentence rule and the later six-sentence limit. Passing the newer limit does not mean this file evaluated the newer prompt.

## Claim-level precision and recall — current Gemma evaluation

| Measure | Current Gemma result |
|---|---:|
| Claim precision | **98.8% (343/347)** |
| Claim recall | **96.9% (95/98)** |
| Claim F1 | **97.9%** |

Four unsupported claims reduce precision: the different-grape/style assertion in 004, Vermentino's very-high acidity in 005, and the altered Cabernet Sauvignon Blanc comparisons in 021/036. Three required facts reduce recall: same-grape identity in 004, Vermentino's high acidity in 005, and Arinto being higher in 005.

007's qualification is accepted following its human full-credit rating. 056's Cabernet comparison is optional, so it is removed from the required-fact denominator rather than counted as delivered. The denominator is therefore 98, with 95 correctly covered. Manual segmentation affects precision; the claim inventory remains available for inspection.

Earlier figures of 93.4% precision, 96.0% recall and 94.6% F1 described the older app-level inventory. The older Gemma-only baseline was 98.8%, 97.9% and 98.4%, respectively. Neither set is the current run's score; use the table above and the matching current summary file.

## Historical record — Improvements and investigations

- **Prompt:** clarified concise, friendly answers and consistent sentence limits; added polite disagreement guidance and an example; strengthened source-based answering; discouraged references to internal context.
- **Kotlin:** corrected alias names being misclassified as a blend and prevented the tested capitalised unfamiliar name from inheriting the invoked grape.
- **Reminder:** removed wording encouraging general knowledge. The reminder's tendency to return to the invoked wine remains relevant when no new subject matches.
- **Broader coverage:** exposed lowercase-name handling and unrelated dispatch that familiar small tests had missed. These are application/context failures rather than automatically Gemma hallucinations.
- **Remaining generation errors:** unsupported names and incorrect identity statements can still occur even when the necessary facts are supplied.

Under the consistently recalibrated four-dimension rubric, the early partial averages rose from **6.80/8 to 7.70/8** across the five small runs. This is an observed trend, not a controlled causal estimate: questions were repeated, several changes happened together, and only one run per version was collected.

## Manual verification and LLM judging

Codex reviewed Gemma's answers against the reference facts and the information supplied by the app's Kotlin code. It assigned the scores; scripts only calculated totals from those scores. Human review then calibrated disputed answers, accepting equivalent meaning rather than requiring word-for-word repetition of the source. These reviews changed some scores, not Gemma's original answers.

A completed blind human review also confirmed alignment on a historical sample: the human reviewer and saved LLM assessment agreed on **30/30 answers (100%)**, with both awarding **60/60 points** after the reviewer's final revisions. The packet hid original case IDs, LLM grades and reasons. This sample covered previously accepted answers, so it supports scoring alignment within that sample rather than demonstrating detection of known errors or validating every factual claim.

For the current 18 October run, the user reviewed all six disputed answers, and the reported whole-answer scores incorporate those judgments. The remaining claim-level annotations and rubric dimensions retain assistant judgments calibrated to that review; they have not each received an independent human audit. The historical blind-review results and current-run calibration are separate checks, both documented in this report.


### Do errors cluster on sparse grape profiles?

**No evidence of that in this set.** All 15 source profiles contain a summary plus body, acidity, tannin, aromas, ageing, origin and known regions. The five below-full-credit answers about known grapes involved Merlot (2 of 7 questions naming it), Garnacha/Grenache (2 of 4), and Shiraz/Syrah (1 of 7). Each has all these fields. The other two involved intentionally unknown subjects, which tests missing-information handling rather than sparse known profiles. Comparisons naming two grapes count toward both grapes' exposure.

Because no sparse core profile was sampled, this test cannot establish whether sparse profiles carry higher risk. The observed failures point to identity reasoning, unsupported names, question routing and missing-subject handling; field presence alone does not prove every requested detail is available.

## Historical record — Blind judging check — human review completed

The user scored a reproducible random sample of **30 answers** from 64 eligible answers. The sample excluded the original 20 questions, all seven previously below-full-credit cases, and later answers discussed or manually checked in this conversation. The packet hid original case IDs, LLM grades and reasons while showing questions, supplied facts and responses.

| Blind-review measure | Result |
|---|---:|
| Exact human–LLM score agreement | **30/30 — 100%** |
| Human sample score | **60/60 — 100%** |
| Saved LLM sample score | **60/60 — 100%** |
| Score disagreements | **0** |




