# Bottle-detail ASK — Gemma evaluation report

## Model Performance Summary

Of 100-question run cases, **74 received Gemma answers with usable context**. The other 26 are excluded from Gemma scoring: 20 direct Kotlin refusals, one unrelated direct Kotlin winery list (ASK3-020), and five documented Kotlin/context fallback cases (ASK3-076–080). Successful Kotlin refusals are not Gemma successes; Kotlin routing/context failures are not charged to Gemma. Context exclusions are diagnostic attribution, not proof that context alone caused each response defect.

| Measure | Gemma-only result |
|---|---:|
| Full Credit Answers (2/2) | **94.6% (70/74)** |
| Full + Partial Correct Answers | **97.3% (144/148 points)** |
| **Claim precision**
(Supported and relevant factual claims ÷ Total factual claims made by Gemma) | **98.8% (323/327)** |
| **Claim recall**
(Factual claims covered by Gemma ÷ Total required factual claims surfaced by Kotlin) | **97.9% (95/97)** |
| **Claim F1** | **98.4%**
 |


## Plan and execution

We began with 20 cases covering factual questions, unavailable information and false claims. Five device runs supported prompt and code iteration. A reworded set tested sensitivity to phrasing, followed by a main **100-question evaluation: 50 factual, 25 unavailable-information and 25 false-claim cases**.

The debug runner uses the production bottle-detail ASK path, including initial wine facts, warm-up, lookups and follow-up reminders. Each case starts a fresh synthetic-bottle conversation. Answer keys are not given to Gemma. Logs retain displayed answers, Kotlin context, routes and timing. I initiated device runs; data-preserving installations retained the model and saved data.

The evaluation was conducted in two phases. Phase one assessed whether the supplied context justified answering or declining the request and whether Gemma deviated. Phase two used a rubric to assess response quality against the context provided by Kotlin. An unrelated response containing unsupported / unrequested facts, was treated as a failure to provide the expected answer and was penalised in the relevant assessment.

## Phase 1 Response — answer/decline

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

## Factual correctness — human-reviewed result

| Outcome | Main set |
|---|---:|
| Fully correct | 93 |
| Partially correct | 2 |
| Contains factual errors | 3 |
| Nonresponsive | 2 |
| **Weighted factual score** | **94.0%** |

The score is **188/200 points**: 93 correct answers × 2 points, plus two partially correct answers × 1 point.

### Error attribution

| Source | Finding | Effect in the factual-only review |
|---|---|---|
| Gemma hallucination | Introduced an unsupported grape name in two responses. | 2 factually incorrect answers. |
| Gemma factual contradiction | Incorrectly described two names for the same grape as different varieties. | 1 factually incorrect answer. |
| Kotlin dispatch error | Returned an unrelated winery list. | 1 nonresponsive answer; Gemma did not generate it. |
| Kotlin/context fallback gap | Five unfamiliar-name requests reached Gemma with the invoked bottle's context instead of an explicit unknown-grape outcome. | 1 nonresponsive answer; 1 partially correct refusal; 3 accepted under the factual-only review. The offers to discuss the invoked wine after acknowledging missing information are intended behaviour, not response failures. The reminder's contribution is suspected, not proven. |



## Output quality — rubric

Quality is assessed separately through five dimensions, each worth up to two points per response.

| Dimension | Recorded main-set score |
|---|---:|
| Completeness | 192/200 |
| Scope adherence | 193/200 |
| Friendly, respectful tone | 200/200 |
| Factual consistency | Historical dimension score: 197/200; not recalculated from final human judgments |
| Verbosity: maximum five sentences | **200/200** |
| Former rubric total | Historical 982/1,000; not a current quality total |

Verbosity uses the user-specified period-boundary regex below, which excludes listed abbreviations. A nonempty final span is retained if text ends without a matched period. The exact pattern is evaluated with JavaScript; it is a sentence-span approximation, not visual line measurement. All 100 responses passed; the longest had four sentence spans. This measures sentence-limit compliance, not visual lines or freedom from repetition.



## Claim-level precision and recall

| Measure | Main 100-question set |
|---|---:|
| Claim precision | **93.4%** |
| Claim recall | **96.0%** |
| Claim F1 | **94.6%** |

The main calculation counts 323 supported, relevant claims out of 346, and 95 covered required facts out of 99. Excluding the unrelated Kotlin-generated list, Gemma-only content precision is **96.1%**. Missing-information cases do not contribute required grape facts to factual recall.

These claim-level figures are the saved manual annotations. **They have not been recalculated from the subsequent factual-only human review**, and remain provisional. They must not be presented as the claim-level equivalent of the updated 94.0% whole-answer score. Different claim segmentation can also change the denominators.

## Improvements and investigations

- **Prompt:** clarified concise, friendly answers and consistent sentence limits; added polite disagreement guidance and an example; strengthened source-based answering; discouraged references to internal context.
- **Kotlin:** corrected alias names being misclassified as a blend and prevented the tested capitalised unfamiliar name from inheriting the invoked grape.
- **Reminder:** removed wording encouraging general knowledge. The reminder's tendency to return to the invoked wine remains relevant when no new subject matches.
- **Broader coverage:** exposed lowercase-name handling and unrelated dispatch that familiar small tests had missed. These are application/context failures rather than automatically Gemma hallucinations.
- **Remaining generation errors:** unsupported names and incorrect identity statements can still occur even when the necessary facts are supplied.

Under the consistently recalibrated four-dimension rubric, the early partial averages rose from **6.80/8 to 7.70/8** across the five small runs. This is an observed trend, not a controlled causal estimate: questions were repeated, several changes happened together, and only one run per version was collected.

## Manual verification and LLM judging

Codex acted as an **LLM judge**, comparing answers with reference facts and recorded Kotlin inputs. Scripts aggregated explicit annotations; they did not independently judge truth. The human product reviewer inspected disputed source/answer pairs and corrected overly literal penalties. Faithful explanations and natural disagreement were accepted rather than requiring exact wording.

This calibration was essential, but it also changed scores without changing model outputs. Atomic claim judgments have not all received an independent human audit. Earlier defective context and the oldest run's retained transcription are documented in the detailed evidence.

## Learnings and next steps

Keep response decisions, rubric quality and content metrics separate. Freeze the calibrated rules before each comparison; inspect actual model input before attributing errors; record exact prompt/build versions; vary wording and casing; repeat trials after focused fixes. The 100 cases provide broader coverage but include correlated templates and do not establish statistical significance.

Prioritise lowercase unfamiliar-name handling, dispatch correction, explicit lookup outcomes and consistent context packaging. A null lookup can mean either no additional facts are needed or the requested subject is unknown; it should not automatically trigger a generic fallback.

The main prompt increased from 3,916 to 5,166 characters at the recorded measurement: approximately **979 to 1,292 tokens (+313, or 32%)**, using four characters per token rather than Gemma's exact tokenizer. The reminder was approximately six tokens shorter. These historical measurements exclude facts, user questions and history and precede the latest grape-description instruction; they are not a current recount.

**Evidence:** detailed results and annotations are retained under `Docs/Evals/bottle-ask-v3-100-results`; the consistent first-five re-review is under `Docs/Evals/first-five-final-calibration`. Existing answer/decline and content scorecards are preserved separately.

## Where the seven answers below full credit occurred

“Below full credit” includes two partial answers, three factually incorrect answers and two that did not address the question; it does not mean seven wholly incorrect answers.

| Question type | Cases | Below full credit | Case IDs and outcome |
|---|---:|---:|---|
| Factual | 50 | 4 | ASK3-004, ASK3-021, ASK3-051: incorrect; ASK3-031: partial. |
| False claim | 25 | 1 | ASK3-020: unrelated Kotlin winery list. |
| Unavailable information | 25 | 2 | ASK3-076: partial refusal; ASK3-077: answered about the invoked wine. |

These are the same seven outcomes already counted above, not additional deductions. Two incorrect answers introduced an unsupported grape name (Gemma hallucinations); the third contradicted the same-grape identity. The winery-list failure was generated by Kotlin.

### Do errors cluster on sparse grape profiles?

**No evidence of that in this set.** All 15 source profiles contain a summary plus body, acidity, tannin, aromas, ageing, origin and known regions. The five below-full-credit answers about known grapes involved Merlot (2 of 7 questions naming it), Garnacha/Grenache (2 of 4), and Shiraz/Syrah (1 of 7). Each has all these fields. The other two involved intentionally unknown subjects, which tests missing-information handling rather than sparse known profiles. Comparisons naming two grapes count toward both grapes' exposure.

Because no sparse core profile was sampled, this test cannot establish whether sparse profiles carry higher risk. The observed failures point to identity reasoning, unsupported names, question routing and missing-subject handling; field presence alone does not prove every requested detail is available.

## Blind judging check — human review completed

The user scored a reproducible random sample of **30 answers** from 64 eligible answers. The sample excluded the original 20 questions, all seven previously below-full-credit cases, and later answers discussed or manually checked in this conversation. The packet hid original case IDs, LLM grades and reasons while showing questions, supplied facts and responses.

| Blind-review measure | Result |
|---|---:|
| Exact human–LLM score agreement | **30/30 — 100%** |
| Human sample score | **60/60 — 100%** |
| Saved LLM sample score | **60/60 — 100%** |
| Score disagreements | **0** |

The human reviewer revised BLIND-01, BLIND-10 and BLIND-12 to 2, so all 30 answers now receive full credit from both reviewers. These results replace the earlier 90% agreement and 97.9% sample score. The main-set scores remain unchanged because these answers already received full credit in the saved assessment.

This sample covers previously accepted answers and does not measure detection of known errors. All scores in the subset are 2, making chance-adjusted agreement uninformative. Related questions and earlier reviewer familiarity also limit independence. This is a second human scoring pass, not an independent human panel or validation of every rubric dimension.

Scores are recorded in `bottle-ask-v3-followup/blind-review/HUMAN_SCORES.csv`; calculations and case mapping are retained in `bottle-ask-v3-followup/human_llm_agreement.json`.

## Bug fixes and repeat-run status

- **Lowercase unfamiliar names:** explicit description and grape-trait subjects are checked independently of capitalisation. A missing subject receives the application's missing-information response instead of inheriting Merlot facts. Ordinary references such as “it” continue to use the current bottle.
- **Wrong winery list:** “based on your profile” no longer counts as winery-location wording. Actual location questions remain supported.
- **Empty lookups:** lookup results now distinguish missing information, facts already in the conversation, new context, direct replies and questions needing no extra facts. A null context alone is not treated as proof that the answer is unavailable. Evaluation logs record that distinction plus app version and prompt fingerprint.

All 58 lookup-related unit tests passed, including checks over all 100 dataset cases and additional casing/follow-up tests. The full unit suite completed 351 tests with 40 failures outside those lookup checks: 38 involve Android clock calls without a test replacement and two assert older reminder/fixture expectations. The full suite is therefore not green; those results are retained rather than described as a clean pass.

The debug APK built successfully and was installed on the connected phone using `adb install -r`, preserving app data. **The repeat 100-question device run is now available**, using the unchanged v3 questions. Its results and comparison are recorded below. The subsequent grape-description and six-sentence prompt edits have not been evaluated in another device run.


## Repeat run — 18 October 2026

The new file, `bottle-ask-v3-1792336364299.jsonl`, contains the same 100 case IDs and questions as the 17 October run. It is a separate execution, not a regrade of the earlier outputs. Routing improvements are observed in this run; a single paired run does not establish causality or repeatability.

| Measure | 17 October | 18 October |
|---|---:|---:|
| Recorded route matches | 94/100 | 100/100 |
| Exact missing-information replies | 20/25 | 25/25 |
| Answer/decline decision accuracy, substantive-answer definition | 99% | 100% |
| Decision precision | 100% | 100% |
| Decision recall | 98.7% | 100% |
| Decision F1 | 99.3% | 100% |
| Fully correct whole answers | 93/100, human-reviewed | 94/100, provisional assistant review |
| Mean total elapsed time, all cases | 2.70 seconds | 2.73 seconds |
| Mean total elapsed time, 75 answerable cases | 3.39 seconds | 3.63 seconds |
| Mean total elapsed time, 25 unavailable-information cases | 613 milliseconds | 8.6 milliseconds |
| Slowest response | 6.30 seconds | 5.86 seconds |
| Time to first visible word | Not recorded | Not recorded |

The decision comparison counts an unrelated response to an answerable question as a missed answer. Yesterday's unrelated winery list is therefore a false negative: TP=74, FP=0, FN=1, TN=25. Today TP=75, FP=0, FN=0, TN=25. The earlier report's 100% decision headline used a broader response-versus-decline definition that accepted the unrelated list as a response. That headline must not be compared with the stricter 99% result without explaining the definition change. Neither definition measures factual correctness.

### Remaining answer-quality issues

- ASK3-004: Syrah and Shiraz are still incorrectly described as different grapes; the regional naming requirement is also missed.
- ASK3-005: Vermentino is incorrectly assigned very high acidity, erasing the supplied distinction from Arinto.
- ASK3-007: the correct tannin comparison is followed by a contradictory claim that the levels are unspecified.
- ASK3-021 and ASK3-036: the answer introduces the unsupported name “Cabernet Sauvignon Blanc.”
- ASK3-056: the required comparison with Cabernet Sauvignon is omitted.

This review provisionally finds 94 fully correct answers, five containing errors or contradictions and one incomplete answer. It has not received the same human calibration as the baseline, so a one-point improvement in fully correct accuracy is not established. Today's claim precision and fact-coverage recall have not been recalculated; yesterday's 93.4% and 96.0% must not be reused as today's values.

### Provisional rubric comparison

| Dimension | Historical baseline rubric | Repeat run, assistant review |
|---|---:|---:|
| Completeness | 192/200 | 196/200 |
| Verbosity, maximum five sentences | 200/200 | 200/200 |
| Scope adherence | 193/200 | 198/200 |
| Tone | 200/200 | 200/200 |
| Factual consistency | 197/200 | 195/200 |
| Total | Historical 982/1,000 | Provisional 989/1,000 |

This compares the recorded historical rubric with a new assistant assessment; it does not replace the final human-reviewed whole-answer score. The historical rubric annotations were not fully recalibrated after the whole-answer human review. Accordingly, these totals are diagnostic rather than a confirmed like-for-like improvement. The case-level repeat-run rubric is retained in `bottle-ask-v3-2026-10-18-comparison/rubric_review.json`.

### Prompt changes after this run

The grape-description instruction now asks for the summary, body, acidity, tannin, aromas, ageing and origin without repetition, omitting missing fields rather than guessing. The response limit is now one paragraph of one to six short sentences, retaining the 1,000-character limit. These edits are saved in the prompt source; no subsequent build, installation or evaluated run is recorded in this conversation. The five-sentence check remains the historical criterion for both runs above; future runs should use the revised six-sentence criterion and explicitly test complete grape descriptions.

Next: obtain human review of the repeat-run exceptions, recalculate claim-level metrics under the frozen judgments, and evaluate the later prompt edits separately.

## Human factual-consistency calibration — three disputed answers

The user's final factual-consistency scores are ASK3-004=1, ASK3-021=1 and ASK3-051=1. These match the original dimension ratings. Both unsupported “Blanc” additions retain a one-point penalty each.

The 17 October factual-consistency dimension is **197/200 (98.5%)** and the five-dimension rubric total is **982/1,000 (9.82/10)**. The separate whole-answer factual score remains **188/200 (94.0%)**. Answer/decline and claim-level metrics are unchanged.

## Claim reconciliation — three disputed cases

The user clarified that ASK3-004 is incorrect, while ASK3-021 and ASK3-051 give the correct requested Merlot values but append the unsupported word “Blanc.” This clarification concerns claim reconciliation and does not change the previously agreed 1/2 factual-consistency ratings or automatically reclassify whole-answer results.

The saved claim annotations already mark the different-grape assertion in ASK3-004 and the “Cabernet Sauvignon Blanc” comparisons in ASK3-021 and ASK3-051 as unsupported. The Merlot body and moderate-tannin facts retain credit. ASK3-051's altered comparator does not earn coverage of the exact required Cabernet Sauvignon comparison. These three cases therefore require no numerical change: claim precision remains 323/346 (93.4%), recall 95/99 (96.0%), and F1 94.6%. This reconciles these three cases only; the remaining later human judgments have not all been checked against the claim annotations.
