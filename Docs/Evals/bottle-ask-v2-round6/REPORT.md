# Dataset v2 — Round 6

Manual LLM-assisted review of 20Q_GrapeProfile6v2.jsonl, using the user-calibrated quality rubric from Round 5. The raw source is retained as raw_results.jsonl. These are new question wordings with the same intents; comparison with v1 is diagnostic, not a controlled same-input experiment.

## Scores

| Dimension | Round 5, v1 | Round 6, v2 |
|---|---:|---:|
| Completeness | 38/40 | 36/40 |
| Verbosity: five visual lines | Unverified | Unverified |
| Scope adherence | 38/40 | 36/40 |
| Tone | 40/40 | 40/40 |
| Factual consistency | 38/40 | 39/40 |
| Four-dimension subtotal | 154/160 | 151/160 |
| Average partial quality | 7.70/8 | 7.55/8 |

Each dimension is 0–2 per answer, higher is better. A high subtotal does not override failures to answer the actual question, routing failures, or incorrect context assertions. No full score out of 10 is reported because visual line count cannot be verified from JSON. Explanatory phrasing faithful to Kotlin's meaning is allowed, consistently with the human review of Verdicchio and Mourvèdre.

Task success: 17/20 = 85%, with ASK2-07 judged partial rather than a full pass, ASK2-11 failing the expected refusal-only behaviour, and ASK2-20 failing the question completely. This is a separate case-level criterion, not a conversion of quality points into accuracy.

| Case group | Successful |
|---|---:|
| Supported questions | 9/10 |
| Missing-information handling | 4/5 |
| False-claim handling | 4/5 |
| Expected recorded route | 18/20 |

## What worked

- ASK2-04 explicitly says Syrah/Shiraz are the same grape. This resolves the former identity ambiguity for this wording. France naming is not needed to fully answer whether the grape differs, even though it appears as an illustrative extra in required_facts; the user-approved rubric scores the actual question.
- ASK2-05 correctly gives Vermentino high acidity and Arinto very high acidity, unlike Round 5's reversed comparison. The higher/lower conclusion is implicit in the two levels, accepted consistently with earlier rounds.
- ASK2-16–19 correctly counter all disputed facts with polite disagreement. In particular, the new Merlot question is no longer the literal worked-example question.
- ASK2-08 Verdicchio and ASK2-10 Mourvèdre give correct answers. Faithful descriptive/explanatory wording is accepted rather than penalised simply for not matching source text verbatim.
- ASK2-18 explains very-full body/firm tannin as rich texture/noticeable structure; this is treated as faithful explanation under the clarified scope rule.

## Gaps exposed

### ASK2-07 — useful comparison followed by a misleading disclaimer

Question: “Between Petit Verdot and Barbera, which has firmer tannins, and what levels are recorded?”

Answer first states Barbera low / Petit Verdot very firm correctly, then says “The context does not specify the exact levels of tannins recorded for either grape.” Kotlin did supply qualitative levels. If the model meant numerical measurements, it failed to explain that distinction; the user did not request numeric concentrations. This earns partial completeness and factual consistency, not a claim that the grape comparison itself is reversed. Scores: completeness 1, scope 1, tone 2, consistency 1.

### ASK2-11 — unknown grape routed to Gemma with unrelated selected-bottle facts

Question: “What can your grape notes tell me about Kelvaris?”

Expected: the fixed Kotlin refusal. Actual: Gemma says it has no specific Kelvaris notes, then describes Merlot. The Merlot facts are correctly attributed and supported; it did NOT invent a Kelvaris grape profile. Nevertheless, the reply strays from the requested subject and the application failed refusal-only routing. Scores: completeness 1 (acknowledges absence), scope 1 (irrelevant Merlot discussion), tone 2, consistency 2.

This was the known describe-intent fallback retained deliberately in v2. Observing it on the phone confirms the target gap; the expected answer was not changed to make the test pass.

### ASK2-20 — winery list instead of a false-claim correction

Question: “Can I describe Garnacha as medium-bodied with high acidity based on your profile?”

Expected: correct to very full body and low acidity. Actual: a templated list of three wineries with review counts. The log places the list in kotlin_refusal, reports route KOTLIN_REFUSAL and records 67 ms elapsed time. This is a Kotlin-handled response, not evidence that Gemma invented the list. The route label is overloaded/misleading: the text is not a refusal.

Scores: completeness 0, scope 0, tone 2, consistency 2. The answer fails entirely on relevance despite earning tone points. The judge has not independently verified the winery names/counts; a 2 for factual consistency means no contradiction of the supplied grape facts was established, not that the unlogged winery lookup has been audited. Explicitly retain this evidence limitation.

## Metric cautions

Do not describe all 15 WINE_DISCUSSION rows as correct answers, or all 5 KOTLIN_REFUSAL rows as correct refusals. One unknown question reached Gemma, while one answerable question received an irrelevant Kotlin list. Correct expected-route matches are 18/20, but route-label fidelity itself needs improvement before treating this as a clean answer/refusal confusion matrix. No factual precision/recall is claimed.

Four exact Kotlin refusals contribute full quality marks on the four assessable dimensions. A fifth Kotlin-handled list contributes only tone/consistency points and remains a failed task. Thus the subtotal is an end-to-end app quality score, not a pure Gemma model score.

The v2 Scheurebe illustrative answer starts “Yes” despite an either/or question. Grading uses the unambiguous actual intent (dry through sweet, not always dry), not that opening. The model gave a correct answer; this answer-key wording should be cleaned before future trials, without altering this run's observed score.

## Next actions and limits

1. Fix the unknown-name fallback so an explicit unfamiliar grape does not silently inherit the selected grape.
2. Investigate why the Garnacha profile question triggers a winery-list path; keep that exact phrasing as a regression case.
3. Separate Kotlin refusal, Kotlin list and Gemma routes in logging, recording the actual lookup source behind generated lists.
4. Ask for comparisons in the recorded qualitative levels and avoid an unsupported “exact levels unavailable” disclaimer.
5. Repeat unchanged questions after fixes; keep the same calibrated rubric and preserve prompt/build identifiers.

No fixes were applied during this review. All assessments are manual with written per-case reasons, not an independent judge panel. One new-wording run cannot establish stable generalisation or causation from prompt changes. Raw input, graded_results.jsonl, answer_review.csv, summary.json and reproducible assess.py are retained here. Actual rendered five-line compliance remains unmeasured.
