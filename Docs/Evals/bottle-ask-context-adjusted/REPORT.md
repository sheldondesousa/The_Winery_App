# Scores adjusted for faulty Kotlin context

ASK-04 and ASK-18 are excluded from every round because their recorded bottle context contains the contradictory Shiraz/Syrah blend instruction. They are excluded, not converted to passes. All other revised semantic, grounding and quality judgments are unchanged. Original 20-case end-to-end accuracy remains 85% in every round. The fixed code has not been evaluated in a fresh device run.

| Metric | Round 1 | Round 2 | Round 3 |
|---|---:|---:|---:|
| Semantic accuracy (18 valid-context cases) | 16/18 = 88.9% | 16/18 = 88.9% | 16/18 = 88.9% |
| Gemma answers only, excluding Kotlin refusals | 11/13 = 84.6% | 11/13 = 84.6% | 11/13 = 84.6% |
| False-claim handling | 2/4 = 50% | 2/4 = 50% | 3/4 = 75% |
| Correct and grounded | 11/18 = 61.1% | 14/18 = 77.8% | 12/18 = 66.7% |
| Manual quality | 2.72/4 | 3.17/4 | 3.00/4 |

The 18-case score includes five exact Kotlin refusals; the separate 13-case score isolates generated Gemma answers. Answer-versus-refusal precision and recall remain 100% (TP=13, FP=0, FN=0, TN=5) on the retained subset; they do not assess factual truth.

Excluding ASK-18 lowers false-claim success percentages because its core correction passed in all rounds. Round 3 retains the Merlot improvement. Round 3 still misses the Cabernet climate comparison and Garnacha body correction. The affected responses may include independent Gemma mistakes; this exclusion does not prove all their errors were caused by Kotlin.

This is a context-adjusted diagnostic score over a smaller subset, not a replacement for the user-visible historical app score. The same exclusion is applied to all rounds. A new run of the full 20 cases is needed to measure the actual fix.
