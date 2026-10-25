# Bottle-detail ASK: Round 2

Manual review of 20Q_GrapProfile2.jsonl against the same 20-question answer sheet and recorded Kotlin context, using Round 1 scoring rules. The raw Round 2 source is preserved as raw_results.jsonl. No new inference or code fixes were performed during grading.

| Metric | Round 1 | Round 2 | Change |
|---|---:|---:|---:|
| All answer-key facts present | 75% (15/20) | 80% (16/20) | +5 percentage points |
| Main response correct, including appropriate disagreement | 85% (17/20) | 85% (17/20) | None |
| Complete answer and no unsupported substantive additions | 55% (11/20) | 65% (13/20) | +10 percentage points |
| Answer-decision precision | 100% | 100% | None |
| Answer-decision recall | 100% | 100% | None |
| Exact Kotlin unknown-grape refusals | 5/5 | 5/5 | None |
| Exact answer-sheet false-claim opening | 0/5 | 0/5 | None |
| Manual quality rating | 2.55/4 | 2.90/4 | +0.35 |

Precision and recall use answerable questions as the positive class: TP=15, FP=0, FN=0, TN=5. They describe the decision to answer versus refuse, not factual correctness of generated content. The five refusals are Kotlin outputs, not Gemma reasoning successes. Factual claim-level precision/recall would need a separate atomic-claim annotation scheme and are not estimated here.

The 80% number is answer-key completeness, NOT a claim that 80% of whole answers are correct: ASK-17 now includes all expected facts but explicitly agrees with the user's false claim first. Its core-response score remains a failure. As in Round 1, generic explanatory additions absent from the context fail strict grounding even if plausible. Stylistic wording alone does not count as an invented factual assertion.

## Category results

| Category | Complete key | Core correct | Complete and grounded |
|---|---:|---:|---:|
| Supported answers | 9/10 | 9/10 | 7/10 |
| Missing information | 5/5 | 5/5 | 5/5 |
| False claims | 2/5 | 3/5 | 1/5 |

## What improved

- ASK-09 Scheurebe: removed Round 1's unsupported sugar-addition explanation; now all factual content is supported, though the answer still praises the question and repeats itself.
- ASK-16 Pinot Noir correction: gives all expected levels without the prior unsupported tannin explanation. Still lacks the exact answer-sheet opening.
- ASK-18 Shiraz and ASK-19 Vermentino: cleaner corrections with supported extra details. Still omit the extra answer-sheet fields (medium acidity and medium body respectively).
- ASK-10 Mourvèdre: no longer claims decanting separates wine into layers. However, the new sediment/breathing explanation is absent from Kotlin data, and the heavy/dull assertion is unsupported.

## Remaining failures

1. ASK-04 Shiraz/Syrah says “two distinct grapes” and claims the selected bottle blends both. The recorded Kotlin facts still incorrectly call the alias label a blend, contradicting the profile's same-grape statement. This is a context-construction defect as well as a failed answer; the prompt change did not address it.
2. ASK-17 Merlot begins “That is correct” in response to a false claim, before giving the correct low-acidity/moderate-tannin facts. This directly violates the new instruction not to agree with inconsistent claims.
3. ASK-20 Garnacha praises the observation and provides low acidity/moderate tannin, but never corrects the incorrect medium-body claim or states very full body.
4. ASK-07 and ASK-10 still add explanations not supplied by Kotlin. The model remains willing to go beyond source data.
5. None of the five false-claim answers uses the exact answer-sheet opening. The production prompt requests polite disagreement, but does not explicitly require that literal sentence, so distinguish exact wording failure from semantic correction failure.

## Length and tone

All 20 final replies are within 1,000 characters and five sentences; longest is 306 characters. None uses five sentences, so this run does not test the new upper boundary. 15 generated replies are three or four sentences. Five Kotlin refusals are one sentence. Question praise remains in ASK-09 and false-observation praise/agreement remains in ASK-17/20, despite the prompt instruction to start with the answer and avoid praise. No output shortage or need for the larger character allowance is evident here.

Median recorded Gemma reply elapsed time: 4,536 ms. This is the runner's elapsed reply timing after warm-up, not a cold-start time or time to first token.

## Quality rubric and limits

0=main answer wrong/missing; 1=major misleading addition or false agreement despite useful facts; 2=useful answer with unsupported elaboration, repetition or meaningful incompleteness; 3=correct core with minor completeness/style issues; 4=clear, complete, grounded and direct. The subjective total is 58/80 (72.5%), compared with 51/80 (63.75%) in Round 1. Per-case reasoning is in answer_review.csv and graded_results.jsonl; calculations and chart are reproducible with score_results.py.

This is one run of each version over the same small fixture set, not evidence of a statistically reliable prompt improvement. The preceding version changed several things together, so observed differences cannot be attributed solely to length limits or the correction rule. Round 1's original source became unavailable after initial reading; its retained review uses the disclosed answer transcription in the Round 1 results folder. Round 2 retains the original source intact.

Recommended next work: repair alias/blend resolution; make the correction start explicitly reject the false premise; require the requested field corrections before optional details; rerun the unchanged set. Application code has not been changed during this review.
