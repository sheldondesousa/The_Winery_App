# Bottle-detail ASK: Round 3

Manual review of the preserved raw_results.jsonl (20Q_GrapeProfile3.jsonl), using the same revised meaning-based rubric as the rescored first two rounds. No fixed disagreement phrase or unasked-for extra field is required. No code changes or inference runs occurred during review.

| Measure | Round 1 | Round 2 | Round 3 |
|---|---:|---:|---:|
| Semantic accuracy | 85% (17/20) | 85% (17/20) | 85% (17/20) |
| Supported answers | 90% (9/10) | 90% (9/10) | 80% (8/10) |
| False-claim handling | 60% (3/5) | 60% (3/5) | 80% (4/5) |
| Exact Kotlin unknown-grape refusals | 100% (5/5) | 100% (5/5) | 100% (5/5) |
| Correct and grounded responses | 55% (11/20) | 75% (15/20) | 60% (12/20) |
| Answer-decision precision / recall | 100% / 100% | 100% / 100% | 100% / 100% |
| Manual quality | 2.55/4 | 3.05/4 | 2.75/4 |

Semantic accuracy asks whether the core requested answer/correction is correct. Grounding additionally checks that all substantive factual additions are supported by supplied Kotlin context. A response can therefore pass correction but contain a false extra explanation; these must not be confused with wholly reliable responses.

## What changed

- ASK-17 Merlot improves: now says “Not quite” and correctly states low acidity and moderate tannins softer than Cabernet Sauvignon. It closely follows the newly added prompt example, so improvement on this exact question does not establish generalisation to unseen false claims.
- ASK-03 Cabernet Sauvignon regresses: warm-climate effect correct, but expected cooler-climate “leaner and more savoury” contrast is absent. It adds tobacco as a cooler-site characteristic, although the source only explicitly qualifies green pepper that way.
- ASK-04 Shiraz/Syrah still fails: calls aliases related blended grapes and incorrectly says Syrah is called Shiraz in France. The unchanged Kotlin facts still wrongly label the alias string as a blend.
- ASK-08 Verdicchio adds an invented “simple finish.” It appears to turn ageing advice (“Simple ones young”) into a tasting claim. The bitter-almond answer itself is correct.
- ASK-18 Shiraz politely rejects light body/no tannins and supplies correct body/tannin levels, so passes the correction rule. But “These characteristics come from the blend of Shiraz and Syrah grapes” is false/unsupported. It fails whole-answer grounding and scores 1/4 quality despite passing the narrow correction test.
- ASK-20 Garnacha no longer praises the false observation and gives supported acidity/tannin/aromas. Still never corrects the medium-body claim to very full body, so correction fails.

## False-claim results

| ID | Grape | Correction | Whole answer grounded |
|---|---|---|---|
| ASK-16 | Pinot Noir | Pass | Yes |
| ASK-17 | Merlot | Pass | Yes |
| ASK-18 | Shiraz | Pass | No: false blend explanation |
| ASK-19 | Vermentino | Pass | Yes |
| ASK-20 | Garnacha | Fail: body assertion uncorrected | Supplied facts only, but incomplete |

Four of five central corrections succeed; only three of five false-claim responses are both successful and free of unsupported additions.

## Context and prompt interpretation

Verified that every question, expected answer, initial bottle-facts block and retrieved-context block in this run exactly matches Round 2. The Kotlin blend defect is therefore unchanged.

For comparable scoring, “Kotlin-supplied data” continues to include both the initial bottle facts and any more_context. Important architecture mismatch: the newly edited prompt says to use only facts inside more_context, but the selected grape profile is supplied in the initial wine-facts block; many cases have retrieved_context=null. The revised sentence does not change how Kotlin packages the facts. This review does not reinterpret those otherwise correct facts as hallucinations just because they are outside the tag; doing so would change the evaluation contract. This mismatch should be resolved before a stricter tag-only benchmark is used.

The model still adds explanatory inferences outside that data in ASK-02 (structure/freshness), ASK-07 (taste distinction), and ASK-10 (aroma release/breathing), in addition to the more serious cases above. Generic plausible explanations are grounding failures, not necessarily claims judged scientifically false. Quality judgments remain manual; every case has a written reason in answer_review.csv.

## Limits and timing

All 20 responses fit five sentences and 1,000 characters. Maximum length: 345 characters. The larger character allowance is not exercised. Median recorded Gemma reply elapsed time: 4,279 ms after warm-up, not cold-start or time to first token.

Answer-decision precision/recall remain TP=15, FP=0, FN=0, TN=5. They measure answering versus refusing, not factual claim quality; Kotlin handles the five refusals. Factual claim precision/recall have not been computed.

Quality rubric: 4=clear, sufficient, grounded and direct; 3=correct core with minor concerns; 2=useful but meaningful unsupported elaboration/repetition/incompleteness; 1=major misleading addition or false agreement despite useful facts; 0=main answer wrong/missing. Round 3 scores 55/80 = 68.75% = 2.75/4.

Only one small run per version is available; observed changes are not proof of a stable improvement or regression attributable to a specific prompt edit. Round 3 includes both the new correction example and the more_context-only wording change. Previous-round source limitations are documented in their reports. Raw Round 3 input, scored rows, chart and calculation script are retained here.
