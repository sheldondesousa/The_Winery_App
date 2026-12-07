# Bottle-detail ASK — consolidated evaluation report

## Main 100-question results at a glance

| Measure | Result |
|---|---:|
| Answer/decline decision | **100%** |
| Answers fully correct | **93% (93/100)** |
| Claim precision | **93.4%** |
| Claim recall | **96.0%** |
| Claim F1 | **94.6%** |

The fully correct result has a **nominal 95% Wilson interval of 86.3–96.6% (about 86–97%)**. Related question templates limit the independence assumption behind that interval. Partial credit raises the separate weighted factual score to **94.0% (188/200)**. Claim metrics are retained from the earlier claim review and remain provisional pending recalculation against the final human judgments.


## Purpose and plan

Evaluate ASK opened from a bottle-detail page: whether the application answers or declines appropriately, and whether its responses are complete, grounded and useful. Kotlin supplies the bottle and grape information; Gemma generates conversational answers unless Kotlin handles the response directly.

The initial tests assessed whether the prompt and supplied context were sufficient to support reliable, valid and rigorous evaluation. Five runs used the original 20 questions: 10 factual, five unavailable-information and five false-claim questions. A sixth run reworded those intents. The main evaluation expanded coverage to 100 questions: 50 factual, 25 unavailable-information and 25 false-claim questions.

The evaluation had two phases. Phase one checked the decision to answer or decline. Phase two assessed response quality against Kotlin's supplied information. Incorrect facts or an unrelated answer were penalised in quality assessment even when the decision to attempt an answer was appropriate.

## Implementation and execution

The debug evaluation runner used the production bottle-detail ASK path, including bottle facts, grape lookups, model warm-up and follow-up reminders. Each question started a fresh synthetic-bottle conversation. Answer keys were withheld from Gemma. Saved results include the question, displayed answer, Kotlin context, response route and timing.

I initiated device runs; data-preserving installations retained the model and saved data. This report consolidates existing results; it does not describe a new device run.

## Response — answer/decline

The intent was to check whether the application attempted to answer answerable questions and declined or acknowledged requests where information was unavailable. Correcting a false claim counts as answering. Factual accuracy and relevance are assessed separately below.

All five initial runs passed this decision check. In the main set, the application responded to all 75 answerable questions and declined or acknowledged missing information for all 25 unavailable-information questions: **100/100 passed**. Under this decision-only definition, precision, recall, accuracy and F1 are all 100%; they add no further distinction here. Kotlin-generated output is included in the application-level result.

The sixth, reworded run retains its historical task assessment; it has not received the same final decision-only recalibration. Its older task-success percentage must not be compared directly with these decision results.

## Assessment rubric

Each response can earn **0, 1 or 2 points per dimension**: 2 meets the requirement, 1 partly meets it, and 0 fails it. Five dimensions give a maximum of 10 points per response.

| Dimension | Requirement |
|---|---|
| Completeness | Cover the facts needed to answer the actual question or correct the disputed claim. When information is unavailable, clearly acknowledge that absence. |
| Verbosity | Stay within five sentences using the agreed sentence-counting rule. The recorded check awards 2 for compliance and 0 for exceeding the limit. |
| Scope adherence | Stay within the supplied information and the requested subject. Accept equivalent wording and faithful explanations; penalise unsupported or irrelevant factual additions. |
| Tone | Be friendly and respectful, including when disagreeing with a false claim. |
| Factual consistency | Agree with the supplied facts; avoid contradictory statements and invented names, values or details. |

**Completeness denominator:** a 100-response assessment can have a maximum of 200 points because an appropriate acknowledgement of missing information can earn completeness credit. This measures fulfilment of the expected response, not just grape-fact coverage. A fact-coverage-only rubric would exclude the 25 unavailable-information questions and have a maximum of 150 points. These definitions must not be mixed.

Verbosity is measured in sentences, not lines on a phone screen. The agreed regex detects certain full stops, excludes listed abbreviations, and retains any final text without a closing full stop. JavaScript runs this pattern:

```regex
(?<!\b(?:[Dd]r|[Mm]r|[Mm]rs|[Mm]s|v|e\.g|i\.e))\.(?=\s+[A-Z]|\s*$)
```

It estimates sentence boundaries; it does not assess repetition or visual wrapping.

## All recorded test runs

The first five rows use the consistent, human-calibrated four-dimension review. The sixth uses its saved contemporary review. Sentence checks were not recalculated for these smaller runs, so their totals are reported out of eight rather than ten.

| Test | Questions | Completeness | Scope | Tone | Factual consistency | Four-dimension average |
|---|---:|---:|---:|---:|---:|---:|
| Round 1 — original set | 20 | 35/40 | 32/40 | 35/40 | 34/40 | 6.80/8 |
| Round 2 — original set | 20 | 36/40 | 36/40 | 35/40 | 35/40 | 7.10/8 |
| Round 3 — original set | 20 | 36/40 | 34/40 | 38/40 | 35/40 | 7.15/8 |
| Round 4 — original set | 20 | 38/40 | 38/40 | 39/40 | 38/40 | 7.65/8 |
| Round 5 — original set | 20 | 38/40 | 38/40 | 40/40 | 38/40 | 7.70/8 |
| Round 6 — reworded v2 set | 20 | 36/40 | 36/40 | 40/40 | 39/40 | 7.55/8 |
| Main v3 set | 100 | 192/200 | 193/200 | 200/200 | Superseded by human review | Historical 7.82/8 |

For the main set, all 100 responses passed the five-sentence check; the longest counted as four sentences. The former 982/1,000 rubric total is historical and is not the current headline quality score.

**The later human review replaces the earlier factual-consistency score of 197/200; use its 188/200 (94.0%) whole-answer result, rather than treating the two as comparable scores for the same assessment.** It is a broader factual/task judgment, not a newly rescored individual rubric dimension. The former combined rubric total has not been recomputed.

These dimension totals are saved assessments. They have not been comprehensively rescored following the later factual-only judgments. In particular, 9.82/10 is not the latest factual correctness score. A high rubric average does not erase an individual factual or task failure.

The sixth run's historical stricter task-success result was 17/20 (85%). It combined relevance, completeness and expected handling; it is not decision-only accuracy or the latest factual-only score.

## Main-set factual correctness — latest human review

This separate whole-answer assessment ignores style, length and eloquence, accepts equivalent semantic meaning, and judges against the supplied facts. It uses the same scale: correct = 2, partial = 1, incorrect or failing to address the question = 0.

| Outcome | Responses | Points |
|---|---:|---:|
| Correct | 93 | 186 |
| Partially correct | 2 | 2 |
| Contains factual errors | 3 | 0 |
| Did not address the question | 2 | 0 |
| **Total** | **100** | **188/200 — 94.0%** |

Fully correct answers account for 93%; the weighted score including partial credit is 94.0%. The latest human decision awarded partial credit to an unfamiliar-name refusal that avoided inventing facts but framed the request as outside wine. Responses that acknowledged missing information and offered to discuss the invoked wine were accepted as intended behaviour.

### Attribution of problems

| Source | Finding | Latest factual outcome |
|---|---|---|
| Gemma hallucination | Introduced an unsupported grape name twice. | 2 incorrect responses. |
| Gemma factual contradiction | Described two names for the same grape as different varieties. | 1 incorrect response. |
| Kotlin dispatch | Produced an unrelated winery list instead of the requested grape answer. | 1 response did not address the question. |
| Missing-lookup/context handling | Five unfamiliar-name questions reached Gemma with existing bottle context. | 1 response did not address the question, 1 earned partial credit, and 3 were accepted. A missing lookup alone is not a response failure. |

The other partial response received partial credit for its explanation. These attributions explain existing outcomes; they are not additional deductions. The reminder may contribute to switching back to the invoked bottle, but the logs do not prove that cause.

## Claim-level precision and recall

These measures count individual statements and required facts, rather than awarding rubric points:

- **Precision:** supported, relevant statements divided by all factual statements made.
- **Recall:** required facts covered divided by all facts needed to answer the questions.
- **F1:** combines precision and recall into one measure.

Unavailable-information questions require an acknowledgement rather than grape facts, so they do not add required facts to the recall denominator. Any volunteered factual statements can still affect precision.

| Test | Supported/relevant statements | Precision | Required facts covered | Recall | F1 |
|---|---:|---:|---:|---:|---:|
| Round 1 | 71/76 | 93.4% | 32/37 | 86.5% | 89.8% |
| Round 2 | 83/87 | 95.4% | 35/37 | 94.6% | 95.0% |
| Round 3 | 86/91 | 94.5% | 34/37 | 91.9% | 93.2% |
| Round 4 | 86/88 | 97.7% | 36/37 | 97.3% | 97.5% |
| Round 5 | 85/86 | 98.8% | 34/37 | 91.9% | 95.2% |
| Round 6 | Not calculated | — | Not calculated | — | — |
| Main v3 set | 323/346 | 93.4% | 95/99 | 96.0% | 94.6% |

Excluding the unrelated Kotlin-generated list, main-set Gemma-only content precision is 323/336 = **96.1%**. This diagnostic exclusion does not remove the application failure from the overall review.

**Status:** these are saved claim-level annotations, not updated calculations following the latest whole-answer judgments. They remain provisional and must not be presented as another expression of the 94.0% factual score. Individual statements can be counted in different defensible ways, which can change these figures.

## Improvements and investigations

- Clarified concise, clear, friendly responses and consistent output limits; added polite correction guidance and a false-claim example.
- Strengthened the instruction to use supplied facts only and discouraged mentions of internal context. Added the expected fields for general grape descriptions.
- Fixed same-grape aliases being interpreted as a blend, and addressed the tested capitalised unfamiliar-name fallback.
- Revised the follow-up reminder. Broader testing exposed lowercase-name handling, irrelevant winery dispatch and switching to the invoked bottle when no new facts were retrieved.
- Human review corrected overly literal judgments, accepted equivalent meaning, and distinguished intended missing-information acknowledgements from actual failures.

Across the first five runs, the comparable rubric average rose from **6.80/8 to 7.70/8**, an increase of 0.90 points, or 11.25 percentage points of the available score. The reworded run exposed remaining weaknesses despite the earlier gains. This is an observed trend, not proof that a particular prompt change caused it.

At the recorded measurement, the main prompt grew from 3,916 to 5,166 characters: approximately 979 to 1,292 tokens, an increase of 313 tokens (32%). These are four-characters-per-token estimates, not Gemma tokenizer measurements; they precede the latest grape-description instruction and exclude facts and conversation history.

## Manual verification, LLM judging and learnings

Codex acted as an LLM judge, comparing responses with answer references and logged Kotlin inputs. Scripts aggregated explicit judgments; they did not independently establish truth. The human product reviewer checked disputed responses and calibrated semantic equivalence and partial credit. Some gains therefore reflect better evaluation judgments rather than changed model output.

Keep decision scores, rubric scores, whole-answer factual scores and claim-level metrics separate. Inspect the actual information supplied before attributing an error to Gemma. Record prompt/build versions, freeze the scoring rules before comparisons, test varied wording and casing, and repeat unchanged questions after focused fixes.

The initial runs repeated 20 questions; the main set includes related question templates. These results do not establish statistical significance. Round 1 relies on a retained initial-read transcription; subsequent runs retain raw result files. The saved records cover seven assessed runs, totalling 220 responses, rather than 220 independent unique questions.

Next priorities are clearer unknown-subject handling, correction of unrelated dispatch, consistent packaging of facts, and a fresh claim-level/rubric recalculation using the final agreed judgments.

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

The debug APK built successfully and was installed on the connected phone using `adb install -r`, preserving app data. **The new 100-question device run and before/after outcome comparison are pending**; existing answer-quality scores are not evidence that the code fixes improved generation. Use the unchanged v3 set, preserve the new JSONL separately, compare each case under the same rules, and keep direct Kotlin refusals separate from Gemma-generated answers. The user manually starts the phone run as agreed.

## Evidence files

- Initial five-run calibrated assessment: [report](first-five-final-calibration/REPORT.md).
- Reworded sixth run: [report](bottle-ask-v2-round6/REPORT.md).
- Main 100-question results: [raw results](bottle-ask-v3-100-results/raw_results.jsonl), [latest factual summary](bottle-ask-v3-100-results/factual_only_summary.json), and [saved claim metrics](bottle-ask-v3-100-results/claim_metrics_summary.json).

This consolidated report uses the latest agreed interpretation where stated; older reports and scorecards are preserved as historical records.
