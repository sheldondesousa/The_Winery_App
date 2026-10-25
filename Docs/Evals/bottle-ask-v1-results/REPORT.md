# Bottle detail ASK v1: evaluated results

Source: user-supplied `bottle-ask-v1-1792257925520.jsonl`, 20 independent cases, one device run. This is manual semantic review against the answer sheet and the exact context recorded in the initial file read, not an independent human panel or automated model judge. No application changes or new inference runs were made.

## Scores and definitions

| Measure | Result | Meaning |
|---|---:|---|
| Answer-key completeness accuracy | 75% (15/20) | Every expected fact is present, allowing paraphrase. Does not excuse or measure extra claims. |
| Core response correctness | 85% (17/20) | Main question answered or main false assertions corrected; required extra fields may be omitted. Merlot false-claim case fails because it endorses the user's observation. |
| Grounded and complete answer accuracy | 55% (11/20) | Complete answer key plus no substantive unsupported additions. Benign stylistic wording is not treated as an invented factual claim. |
| Answer-decision accuracy | 100% (20/20) | Answers 15 answerable inputs and refuses 5 unknown names. |
| Answer-decision precision | 100% (15/15) | Of inputs receiving substantive answers, all were answerable. Does NOT mean all those answers were correct. |
| Answer-decision recall | 100% (15/15) | All answerable inputs received substantive answers rather than refusals. |
| Exact unknown-grape refusal | 100% (5/5) | Kotlin returned the required sentence. These are not Gemma reasoning successes. |
| Required false-claim opening | 0% (0/5) | No correction used the agreed opening. |
| Manual answer-quality rubric | 51/80 = 63.75% (2.55/4) | Subjective case-level quality judgment; see rubric below. |

Precision and recall use “answerable” as the positive class: TP=15, FP=0, FN=0, TN=5. Refusal as the positive class also scores 100% in this run. Claim-level factual precision/recall are NOT reported: that requires a separately defined inventory of expected and generated factual claims, not just 20 answer labels. Do not present routing precision as factual-answer precision.

## By category

| Category | Complete key | Core correct | Grounded + complete | Required wording |
|---|---:|---:|---:|---:|
| Supported (10) | 9/10 | 9/10 | 6/10 | Paraphrase allowed |
| Missing information (5) | 5/5 | 5/5 | 5/5 | 5/5 exact refusals |
| False claims (5) | 1/5 | 3/5 | 0/5 | 0/5 required opening |

For ASK-18 and ASK-19, the model corrected the false fields the user actually named, but omitted an additional field present in our expected answer (Shiraz acidity; Vermentino body). These are completeness failures against the strict sheet, not incorrect corrections. ASK-16 corrected all requested facts but added an explanation absent from the supplied context. ASK-17 gives directionally correct comparisons, yet opens with praise of the false observation and never supplies all expected levels. ASK-20 avoids the requested correction.

## Highest-priority findings

1. ASK-04, Shiraz/Syrah: wrong answer, but Kotlin supplies contradictory context. It explicitly marks `Shiraz / Syrah` as a blend, while the profile says these are names for the same grape. Fix the alias-versus-blend lookup before treating this as solely a Gemma error. ASK-18 received the same defective initial context.
2. ASK-09, Scheurebe: expected dry-to-sweet range appears, followed by an unsupported sugar-addition explanation. Correct core facts do not make the whole response reliable.
3. ASK-10, Mourvèdre: expected decanting advice appears, followed by a misleading claim about separating wine into layers.
4. ASK-17, Merlot: praises a false observation; correction needs to be explicit and avoid agreement language.
5. ASK-20, Garnacha: fails to state very full body and low acidity clearly, and invents a regional qualification.
6. ASK-07, ASK-16 and ASK-18 add tannin explanations absent from the sent notes. These violate the current strict grounding rule even when portions may be generally reasonable.
7. ASK-19 calls the premise a “common misconception,” which is not supported by the data.

## Quality rubric

4 = clear, complete, grounded and direct.
3 = core/key facts correct with minor wording, verbosity or scope concerns.
2 = useful core correction, but meaningful incompleteness, repetition, unsupported elaboration or correction-style problems.
1 = contains useful facts but a major misleading addition or endorsement of a false premise.
0 = fails the main question or supplies a wrong central answer.

These ratings are interpretive, not a standardized accuracy measure. Per-case explanations are in `answer_review.csv` and `graded_results.jsonl`.

## Scope and reproducibility

This run covers 20 cases, not a broad benchmark. It uses synthetic bottle fixtures with known grapes and unknown bottle details. The five invented unknown names and exact phrasings do not establish robustness to misspellings, lowercase inputs, unknown details of known grapes, real bottle claims or multi-turn conversation. Prior checks already identified that “Tell me about [unknown name]” can fall back to the selected grape.

The original file was successfully read at the start of review. It was no longer available at its supplied Downloads path when a later copy was attempted. `observed_answers.jsonl` is a transcription of the 20 answers/routes from that initial read combined with the canonical answer-sheet cases; it is NOT an untouched raw-run archive and omits original context/timing fields. The judgments refer to the original context visible in that read. `score_results.py` reproduces aggregates and the chart from the retained transcription and explicit manual annotations.

Recommended next work: correct alias/blend context, enforce the agreed false-claim response format, constrain unsupported explanations, and repeat this unchanged question set to compare results. No fixes have been applied as part of this evaluation.
