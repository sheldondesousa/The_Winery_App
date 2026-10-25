# Revised scoring for both ASK rounds

This report supersedes the earlier answer-sheet completeness metric as the primary accuracy measure. Both rounds use the user's clarified rule: false-claim handling passes if the response politely rejects the premise and corrects every disputed fact with Kotlin data. No fixed wording or extra unasked-for attribute is required. Supported answers and exact Kotlin refusal criteria are unchanged. No new model run occurred.

| Metric | Round 1 | Round 2 |
|---|---:|---:|
| Semantic accuracy | 17/20 = 85% | 17/20 = 85% |
| Supported questions | 9/10 = 90% | 9/10 = 90% |
| Unknown-grape refusals | 5/5 = 100% | 5/5 = 100% |
| False-claim handling | 3/5 = 60% | 3/5 = 60% |
| Correct and grounded responses | 11/20 = 55% | 15/20 = 75% |
| Answer-decision precision | 100% | 100% |
| Answer-decision recall | 100% | 100% |
| Manual quality rating | 51/80 = 2.55/4 | 61/80 = 3.05/4 |

Accuracy grades the core answer/correction; correct and grounded additionally rejects unsupported substantive additions. Thus a correct central fact can pass semantic accuracy while the whole reply fails grounding. Precision/recall measure answering versus refusing: TP=15, FP=0, FN=0, TN=5 for both rounds. They do not measure factual claim precision/recall. Kotlin, not Gemma, handles the five unknown-grape refusals.

False-claim outcomes in both rounds: ASK-16 Pinot Noir, ASK-18 Shiraz and ASK-19 Vermentino pass; ASK-17 Merlot and ASK-20 Garnacha fail. Merlot endorses the false premise and Garnacha never corrects the body assertion. Round 2's now acceptable omission of unasked-for fields makes ASK-18 and ASK-19 grounded semantic passes; Round 1's corresponding replies still contain unsupported additions.

The prior 75%/80% figures measured presence of every answer-sheet field, not this clarified success criterion, so they should not be compared directly to the new 85% figures. The earlier 0/5 exact-opening statistic is retired as a success measure. The previous interpretation that only one Round 2 correction was fully complete is not a fair measure of the clarified task: three corrections pass.

Quality rubric retained: 4=clear, complete for the actual question, grounded and direct; 3=correct core with minor concerns; 2=useful but meaningfully incomplete, repetitive or with unsupported elaboration; 1=major misleading addition/false agreement despite useful facts; 0=main answer wrong or missing. Round 2 ASK-16/18/19 each rises from 3 to 4 because the only remaining noted shortcomings were exact wording or unasked-for fields. Round 1's three analogous scores remain 2 because substantive unsupported explanations persist. This is subjective manual review rather than a standardized quality benchmark.

The Kotlin Shiraz/Syrah alias-versus-blend defect still contributes to ASK-04's failure in both rounds. One small run per version cannot establish a statistically reliable improvement. Raw response sources and their provenance limitations remain documented in the original round reports. No application or prompt changes were made during rescoring.

Per-case records: round1_review.csv and round2_review.csv. Aggregate calculations and chart can be reproduced with rescore.py.
