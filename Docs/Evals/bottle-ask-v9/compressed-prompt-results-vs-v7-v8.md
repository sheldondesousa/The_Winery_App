# v7 questions on the compressed prompt (5a59a626) compared with v8 (new prompt, f9bdebd3) and v7 (old prompt, 50196ee0)

Source: `V9_400QNewPromptCompressed.jsonl` (400 rows, one run, compressed prompt `5a59a626`, same 400 questions as v7 and v8). Same scope as the v7 and v8 tables: 375 questions, with the 25 "detail the notes lack" questions (ASK7-151 to 175) left out. The v7 and v8 columns are copied from `bottle-ask-v7/v7-results-table.md` and `bottle-ask-v8/new-prompt-results-vs-v7.md`.

How this was scored: counts under Retrieval, Conveyed and Data Errors come from the run file. Relevancy grades and claims were graded by one reader (Claude) from the context Kotlin supplied, using the v7 rubric (2 = fully correct, 1 = partly correct, 0 = wrong). **Unlike v8, there was no case-by-case review with the owner**, so these grades are a first pass and the borderline calls below have not been ruled on. v7 used eight Sonnet judges plus a hand review; v8 used one reader plus a review with the owner. Treat differences of a few points as within grading noise.

Calls I made (to be confirmed or overturned): an answer that adds a flourish the notes do not support ("a balanced profile", "bright and complex", "rich and sweet") is partial, as in v8 ("very rich"); a right value followed by "I don't have information on whether it is light-bodied" when the notes say full is partial; a correct value that is muddled with another grape's facts (ASK7-343, 314) is wrong; the four planned declines that leaked to Gemma (365, 381, 388, 397) are all wrong, because Gemma answered from a similar grape (in v8, 365 and 388 were counted fully correct).

| | Version 7 (old prompt) | Version 8 (new prompt) | Version 9 (compressed prompt) |
|---|---|---|---|
| **Retrieval** | | | |
| Context added to the prompt, out of the 300 questions Gemma was expected to write | 100% (300 of 300) | 100% (300 of 300) | 100% (300 of 300) |
| **Conveyed** | | | |
| Answered when an answer was expected | 100% (300 of 300) | 100% (300 of 300) | 100% (300 of 300) |
| Declined when a decline was expected | 94.7% (71 of 75) | 94.7% (71 of 75) | 94.7% (71 of 75) |
| **Data Errors** | | | |
| Code surfaced incorrect info | 1.7% (5 of 300) | 1.7% (5 of 300) | 1.7% (5 of 300) |
| Code error | 5.3% (4 of 75) | 5.3% (4 of 75) | 5.3% (4 of 75) |
| Code wrongly declined (reply check removed) | 0% (0 of 300) | 0% (0 of 300) | 0% (0 of 300) |
| **Relevancy to questions (based on code supplied data)** | | | |
| Answers fully correct, app | 93.6% (351 of 375) | 90.1% (338 of 375) | 86.1% (323 of 375) |
| Answers partially correct, app | 3.5% (13) | 5.6% (21) | 9.3% (35) |
| Answers wrong, app | 2.9% (11) | 4.3% (16) | 4.5% (17) |
| Answers fully correct, Gemma | 94.2% (278 of 295) | 90.5% (267 of 295) | 85.4% (252 of 295) |
| Answers partially correct, Gemma | 4.4% (13 of 295) | 7.1% (21 of 295) | 11.9% (35 of 295) |
| Answers wrong, Gemma | 1.4% (4 of 295) | 2.4% (7 of 295) | 2.7% (8 of 295) |
| **Performance - Overall App** | | | |
| Claims precision | 94.1% (760 of 808) | 92.5% (558 of 603) | 91.0% (659 of 724) |
| Claims recall | 97.5% (775 of 795) | 96.4% (766 of 795) | 97.6% (776 of 795) |
| Claims F1 | 95.7% | 94.4% | 94.2% |
| **Performance - Gemma** | | | |
| Claims precision | 95.1% (752 of 791) | 95.1% (558 of 587) | 93.3% (659 of 706) |
| Claims recall | 98.6% (700 of 710) | 97.9% (695 of 710) | 98.7% (701 of 710) |
| Claims F1 | 96.8% | 96.5% | 96.0% |

The claims precision counts are not comparable across the three columns. Each used different sentence-counting rules (eight judges in v7, one reader in v8, one reader again here with my own rules: every sentence that is not a decline, offer or "limited evidence" note counts, and I marked 47 sentences unsupported). Recall is the more stable row: 701 of 710 required facts were conveyed by Gemma, missed in ASK7-015, 028, 052, 053, 056, 065, 092, 099 and 343.

## Confidence intervals (95% Wilson, each run on its own)

| Result | Version 7 | Version 8 | Version 9 |
|---|---|---|---|
| Answers fully correct, app | 90.7% to 95.7% | 86.7% to 92.8% | 82.3% to 89.3% |
| Answers fully correct, Gemma | 91.0% to 96.4% | 86.6% to 93.4% | 80.9% to 89.0% |
| Claims precision, app | 92.2% to 95.5% | 90.2% to 94.4% | 88.7% to 92.9% |
| Claims recall, app | 96.1% to 98.4% | 94.8% to 97.4% | 96.3% to 98.5% |
| Claims precision, Gemma | 93.3% to 96.4% | 93.0% to 96.5% | 91.3% to 95.0% |
| Claims recall, Gemma | 97.4% to 99.2% | 96.5% to 98.7% | 97.6% to 99.3% |

The v7 and v9 intervals for "fully correct, app" do not overlap (90.7% to 95.7% against 82.3% to 89.3%). The v8 and v9 intervals overlap, so v8 to v9 is not a clear drop on its own.

## By category, against the 90% pass rule

| Category | Questions | Version 7 | Pass? | Version 8 | Pass? | Version 9 | Pass? |
|---|---|---|---|---|---|---|---|
| Internal, answerable | 100 | 87.0% | No | 84.0% | No | 76.0% | No |
| Internal, false claims | 50 | 92.0% | Yes | 82.0% | No | 90.0% | Yes |
| Internal, no data (invented grape) | 25 | 100% | Yes | 100% | Yes | 100% | Yes |
| External, answerable | 100 | 98.0% | Yes | 95.0% | Yes | 93.0% | Yes |
| External, false claims | 50 | 94.0% | Yes | 94.0% | Yes | 76.0% | No |
| External, no data (country with no rows) | 50 | 96.0% | Yes | 92.0% | Yes | 92.0% | Yes |
| Overall | 375 | 93.6% | Yes | 90.1% | Yes | 86.1% | **No** |

The overall result is below the 90% rule: 338 of 375 are needed and the run has 323.

## Latency (Gemma replies and Kotlin replies among the 375 assessed questions)

| Measure | Gemma, v7 | Gemma, v8 | Gemma, v9 | Kotlin, v7 | Kotlin, v8 | Kotlin, v9 |
|---|---|---|---|---|---|---|
| Time to first word, median | 0.71 s | 0.68 s | 0.69 s | not recorded | not recorded | not recorded |
| Time to first word, average | 0.63 s | 1.09 s | 0.62 s | not recorded | not recorded | not recorded |
| Time to first word, most common range | 0.4 to 0.5 s | 0.6 to 0.7 s | 0.4 to 0.5 s | not recorded | not recorded | not recorded |
| Full reply, median | 4.9 s | 4.0 s | 4.2 s | 0.015 s | 0.015 s | 0.014 s |
| Full reply, slowest 5% | 7.3 s | 8.2 s | 7.4 s | 0.044 s | 1.56 s | 0.057 s |
| Full reply, average | 5.15 s | 4.32 s | 4.35 s | 0.028 s | 0.111 s | 0.027 s |
| Full reply, most common range | 4 to 5 s | 3 to 4 s | 3 to 4 s | 0.01 to 0.02 s | 0.01 to 0.02 s | 0.01 to 0.02 s |

Speed is the same as v8. The v8 averages were pushed up by cold starts after crashes; this run has no such outliers.

## What changed between the prompts (same string tests on the Gemma-written answers)

| Check | Old prompt (v7) | New prompt (v8) | Compressed (v9) |
|---|---|---|---|
| Extracted answers that do not credit wine enthusiasts or reviewers | 2 | 18 | 3 |
| False decline on an answerable origin question (ASK7-056, 061, 066) | 0 | 3 | 0 (056 is partial: it lists regions but never says where it began) |
| Garbled opening words ("I Robot", "Isto" and so on) | 0 | 6 | 0 found |
| "softer than Cabernet" said of grapes whose notes do not say it | 1 | 6 | 1 |
| Cellaring advice instead of the stated years (ASK7-048, 052, 053) | 3 | 3 | 3 |
| Average Gemma answer length | 218 characters | 173 characters | 197 characters |

## The answers that are not fully correct (52 of 375)

- **Wrong, Kotlin (5):** 022, 058, 064, 075, 149 (winery lists), unchanged.
- **Wrong, Kotlin leak (4):** 365, 381, 388, 397 (a planned decline that reached Gemma, which answered from a similar grape).
- **Wrong, Gemma (8):** 015 (sharp or soft: answered from tannin, never gave the medium acidity), 028 (tannin question, answered with styles), 052 and 053 (cellaring: no "drink young" and "best enjoyed over time" against 3 to 8 years), 065 (origin given as Portugal, notes say France), 092 (said Airén is higher in acidity than Pinotage, the reverse), 314 (said the notes show light body when they say full), 343 (repeated the false claim of low acidity as an enthusiast view).
- **Partial (35):** 006, 012, 019, 020, 025, 033, 037, 045, 047, 048, 056, 063, 095, 099, 108, 109, 145, 147, 242, 258, 273, 277, 286, 288, 293, 301, 308, 311, 312, 325, 331, 332, 341, 346, 349.

About ten of the partials are flourish-only cases (012, 019, 020, 242, 258, 273, 286, 288, 293, 045). If the owner rules those fully correct, the app result is 333 of 375 (88.8%), still below the 90% rule but within a few answers of v8.

## Observations

- The compressed prompt fixed what v8 broke: enthusiast credit is back (3 misses against 18), the three false declines on origin and the garbled opening words are gone, and speed is unchanged.
- It introduced a new pattern, mostly in the external false-claim set: Gemma gives the right value but then says "I don't have specific information confirming..." or "I can't confirm or deny your statement" (301, 311, 331, 341, 349 and similar). This is the main reason external false claims fell from 94% to 76%.
- Internal answerable is the weakest category in all three runs (87%, 84%, 76%); in v9 the cause is short answers that drop the asked-for value (015, 028, 052, 053) plus small unsupported flourishes.
- The `V7_400Q_OldPrompt.jsonl` file in this folder carries prompt `f9bdebd3` and its answers are identical to `V8_400QNewPrompt.jsonl`, so it cannot be the run behind the v7 column (old prompt `50196ee0`). The v7 column here is the published table, not a re-grade of that file.
