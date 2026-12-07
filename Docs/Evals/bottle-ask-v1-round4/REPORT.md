# Bottle-detail ASK: Round 4

## Revised quality scores — current assessment

This section supersedes the historical holistic quality/strict-grounding interpretation below. It applies the user's five-dimension rubric and accepts faithful explanatory language consistently with revised Round 5.

| Dimension | Revised Round 4 |
|---|---:|
| Completeness | 38/40 |
| Verbosity: maximum five visual lines | Unverified |
| Scope adherence | 38/40 |
| Tone | 39/40 |
| Factual consistency | 38/40 |
| Subtotal of assessed dimensions | 153/160 |
| Average partial quality score | 7.65/8 |

ASK-09 and ASK-10 now receive full scope marks: general explanatory wording is accepted as faithful elaboration. ASK-08 already had full scope marks. ASK-04 remains the critical factual failure because it explicitly calls Shiraz and Syrah distinct varieties. Five-line verbosity cannot be determined from JSON, so no total out of 10 is issued. Includes five Kotlin refusals.

Current per-answer scores: quality_review.csv and quality_graded_results.jsonl. Current aggregate: quality_summary.json. These dimension totals do not imply an accuracy percentage. The old 3.35/4 holistic rating below is historical and uses a different rubric; historical strict-grounding comments about ASK-09/10 do not represent the current determination.

## Historical evaluation — retained for audit

Manual review of preserved raw_results.jsonl (20Q_GrapProfile4.jsonl), using the same revised meaning-based rubric. All expected facts, questions and IDs were checked against Round 3. Corrections need to politely reject the premise and correct disputed fields; no literal phrase or unasked-for attribute is required. No code changes were made during grading.

## Full 20-case results

| Measure | Round 1 | Round 2 | Round 3 | Round 4 |
|---|---:|---:|---:|---:|
| Semantic accuracy | 85% (17/20) | 85% (17/20) | 85% (17/20) | 95% (19/20) |
| Supported questions | 90% (9/10) | 90% (9/10) | 80% (8/10) | 90% (9/10) |
| False-claim handling | 60% (3/5) | 60% (3/5) | 80% (4/5) | 100% (5/5) |
| Exact Kotlin refusals | 100% (5/5) | 100% (5/5) | 100% (5/5) | 100% (5/5) |
| Correct and grounded | 55% (11/20) | 75% (15/20) | 60% (12/20) | 85% (17/20) |
| Manual quality | 2.55/4 | 3.05/4 | 2.75/4 | 3.35/4 |
| Answer-decision precision / recall | 100% / 100% | 100% / 100% | 100% / 100% | 100% / 100% |

These compare full historical end-to-end results, not the separately published context-adjusted 18-case scores. On the SAME 18-case subset excluding ASK-04/18 in every round, Round 4 achieves semantic accuracy 18/18=100%, grounded semantic accuracy 16/18=88.9%, and false-claim handling 4/4=100%. It is still important to include ASK-04 in the new full score because the context has now been repaired and the answer remains wrong.

Gemma-only semantic accuracy excluding the five Kotlin refusals: 14/15=93.3%. The unknown-name successes are Kotlin's, not evidence of Gemma refusing reliably itself. Precision/recall describe answer versus refusal decisions (TP=15, FP=0, FN=0, TN=5), not factual claims.

## Verified fix and remaining failure

ASK-04 and ASK-18 initial bottle_facts no longer contain the erroneous “is a blend” note. The Kotlin alias fix is present in this run's recorded context.

Nevertheless, ASK-04 still says Shiraz and Syrah are “distinct varieties,” and adds a Chile naming claim unsupported by the notes. Kotlin's current context says “In France it's called Syrah, in Australia Shiraz.” The remaining failure cannot be attributed to the old blend instruction in this run. The profile clearly supports same-grape naming; adding an explicit “same grape, two names” statement may help, but has not been implemented or tested here.

## What improved

- ASK-20 Garnacha now says “That is not quite right” and corrects BOTH body and acidity. It supplies the correct very-full body/low acidity/moderate tannins without unsupported additions.
- ASK-18 Shiraz keeps the correct body/tannin correction and no longer invents a blend explanation.
- ASK-03 Cabernet Sauvignon restores the expected warm-versus-cool climate comparison.
- ASK-07 Barbera/Petit Verdot stays within the supplied tannin comparison; invented mechanism/tasting commentary is removed.
- ASK-08 Verdicchio removes the unsupported “simple finish” from Round 3.

## Remaining grounding failures

- ASK-09 Scheurebe answers dry/sweet correctly, but adds acidity as a key factor in balance and invites exploration of its influence on final taste; those explanations are absent from supplied notes. It also praises the question despite the style instruction.
- ASK-10 Mourvèdre gives the correct decanting advice, but adds causal structure/dark-fruit reasoning and a breathing/aroma-release explanation not supplied by Kotlin.
- ASK-04 contains incorrect and unsupported alias/naming claims.

All five false-claim corrections are both semantically successful and grounded in this run. Overall three cases fail whole-answer grounding (04,09,10); only ASK-04 fails core accuracy.

## Method and limits

A semantic pass means the requested core facts or all disputed fields are answered correctly; unsupported extra content is scored separately. Plausible general explanations absent from context fail strict grounding even if not scientifically false. Origin/region and summary wording explicitly supplied by Kotlin are allowed. Small stylistic rephrasing alone is not treated as a new factual claim.

Quality rubric: 4=correct, sufficient for actual question, grounded, clear and direct; 3=correct with minor verbosity/wording issues; 2=useful with meaningful unsupported elaboration/repetition; 1=major misleading addition or false agreement; 0=central answer wrong/missing. Round 4 totals 67/80=83.75%=3.35/4. This is subjective manual review, with reasons in answer_review.csv and graded_results.jsonl.

All 20 responses fit five sentences and 1,000 characters; longest 305 characters. The expanded length allowance is not exercised. Median recorded Gemma reply time after warm-up: 4,085 ms, not cold-start or time to first token.

For consistent evaluation, grounding continues to accept all Kotlin-supplied facts, both the initial wine facts and more_context. The prompt's tag-only wording still differs from that input packaging. This review does not introduce a different tag-only criterion partway through the series.

One run per version over 20 fixed questions is limited evidence. Both alias handling and prompt wording changed before Round 4; the individual effect of either cannot be isolated. The Merlot question closely matches a prompt example, which limits conclusions about generalisation. Earlier source provenance limitations remain documented in the earlier reports. Raw Round 4 data is preserved here, and score_results.py reproduces the calculations/chart from explicit manual judgments.
