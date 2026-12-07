# v7 questions on the new prompt (f9bdebd3) compared with the v7 table (old prompt, 50196ee0)

Source: `V8_400QNewPrompt.jsonl` (400 rows, one run, new prompt `f9bdebd3`, same 400 questions as v7). Same scope as the v7 table: 375 questions, with the 25 "detail the notes lack" questions (ASK7-151 to 175) left out.

How this was scored: counts under Retrieval, Conveyed and Data Errors come from the run file. Relevancy grades and claims were graded by one reader (Claude) from the context Kotlin supplied, using the v7 rubric (2 = fully correct, 1 = partly correct, 0 = wrong). The answers first graded partial or wrong were then reviewed case by case with the owner, and the final grades below apply those rulings. The v7 column is yesterday's table, which used eight Sonnet judges and a hand review of the judge's partials.

Rulings that shaped the result: attributing extracted values to "the tasting notes", "described as" or "is said to" was accepted as crediting the source, except where the answer stated the data as plain fact; a right value with a muddled or foreign opening word stayed partial or became wrong (ASK7-345, an invented source name, is wrong); unsupported extras ("very rich", "softer than Cabernet") kept an answer partial; a question about where a grape was "first grown" is not answerable from the notes, so saying so is correct (ASK7-061), and a garbled version of that is partial (ASK7-056).

| | Version 7 (old prompt) | New prompt |
|---|---|---|
| **Retrieval** | | |
| Context added to the prompt, out of the 300 questions Gemma was expected to write | 100% (300 of 300) | 100% (300 of 300) |
| **Conveyed** | | |
| Answered when an answer was expected | 100% (300 of 300) | 100% (300 of 300) |
| Declined when a decline was expected | 94.7% (71 of 75) | 94.7% (71 of 75) |
| **Data Errors** | | |
| Code surfaced incorrect info | 1.7% (5 of 300) | 1.7% (5 of 300) |
| Code error | 5.3% (4 of 75) | 5.3% (4 of 75) |
| Code wrongly declined (reply check removed) | 0% (0 of 300) | 0% (0 of 300) |
| **Relevancy to questions (based on code supplied data)** | | |
| Answers fully correct, app | 93.6% (351 of 375) | 90.1% (338 of 375) |
| Answers partially correct, app | 3.5% (13) | 5.6% (21) |
| Answers wrong, app | 2.9% (11) | 4.3% (16) |
| Answers fully correct, Gemma | 94.2% (278 of 295) | 90.5% (267 of 295) |
| Answers partially correct, Gemma | 4.4% (13 of 295) | 7.1% (21 of 295) |
| Answers wrong, Gemma | 1.4% (4 of 295) | 2.4% (7 of 295) |
| **Performance - Overall App** | | |
| Claims precision | 94.1% (760 of 808) | 92.5% (558 of 603) |
| Claims recall | 97.5% (775 of 795) | 96.4% (766 of 795) |
| Claims F1 | 95.7% | 94.4% |
| **Performance - Gemma** | | |
| Claims precision | 95.1% (752 of 791) | 95.1% (558 of 587) |
| Claims recall | 98.6% (700 of 710) | 97.9% (695 of 710) |
| Claims F1 | 96.8% | 96.5% |

The claims precision counts are not directly comparable. The new answers are shorter (about 173 characters against 218), and the sentence counting rules here are mine, not the judges'.

## Confidence intervals (95% Wilson, each run on its own)

| Result | Version 7 | New prompt |
|---|---|---|
| Claims precision, app | 92.2% to 95.5% | 90.2% to 94.4% |
| Claims recall, app | 96.1% to 98.4% | 94.8% to 97.4% |
| Claims precision, Gemma | 93.3% to 96.4% | 93.0% to 96.5% |
| Claims recall, Gemma | 97.4% to 99.2% | 96.5% to 98.7% |
| Answers fully correct, app | 90.7% to 95.7% | 86.7% to 92.8% |
| Answers fully correct, Gemma | 91.0% to 96.4% | 86.6% to 93.4% |

## By category, against the 90% pass rule

| Category | Questions | Version 7 | Pass? | New prompt | Pass? |
|---|---|---|---|---|---|
| Internal, answerable | 100 | 87.0% | No | 84.0% | No |
| Internal, false claims | 50 | 92.0% | Yes | 82.0% | No |
| Internal, no data (invented grape) | 25 | 100% | Yes | 100% | Yes |
| External, answerable | 100 | 98.0% | Yes | 95.0% | Yes |
| External, false claims | 50 | 94.0% | Yes | 94.0% | Yes |
| External, no data (country with no rows) | 50 | 96.0% | Yes | 92.0% | Yes |
| Overall | 375 | 93.6% | Yes | 90.1% | Yes |

The overall result is exactly on the 90% rule: 338 of 375 are needed and the run has 338.

## Latency (calculated the same way: Gemma replies and Kotlin replies among the 375 assessed questions)

| Measure | Gemma, v7 | Gemma, new prompt | Kotlin, v7 | Kotlin, new prompt |
|---|---|---|---|---|
| Time to first word, median | 0.71 s | 0.68 s | not recorded | not recorded |
| Time to first word, average | 0.63 s | 1.09 s | not recorded | not recorded |
| Time to first word, most common range | 0.4 to 0.5 s | 0.6 to 0.7 s | not recorded | not recorded |
| Full reply, median | 4.9 s | 4.0 s | 0.015 s | 0.015 s |
| Full reply, slowest 5% | 7.3 s | 8.2 s | 0.044 s | 1.56 s |
| Full reply, average | 5.15 s | 4.32 s | 0.028 s | 0.111 s |
| Full reply, most common range | 4 to 5 s | 3 to 4 s | 0.01 to 0.02 s | 0.01 to 0.02 s |

The averages and the slowest 5% are pushed up by the first question after each restart of the run (the run was resumed after crashes), when the engine starts cold. The medians are not.

## What changed between the prompts (same string tests on both runs' Gemma-written answers)

| Check | Old prompt | New prompt |
|---|---|---|
| Extracted answers that do not credit wine enthusiasts or reviewers | 2 | 18 |
| False decline on an answerable origin question (ASK7-056, 061, 066) | 0 | 3 |
| Garbled opening words ("I Robot", "I Sympathize", "Isto", "Ilya's", "I't have", odd capitals) | 0 | 6 |
| "softer than Cabernet" said of grapes whose notes do not say it | 1 | 6 |
| "Cabernet Sauvignon Blanc" slip | 1 | 2 |
| Cellaring advice instead of the stated years (ASK7-048, 052, 053) | 3 | 3 |
| Average Gemma answer length | 218 characters | 173 characters |

The new prompt has no table of sources, so it does not say that the extracted data is unverified or that wine enthusiasts should be credited. Kotlin's own heading on each extracted block is the only place that asks for the credit.

## The answers that are not fully correct (37 of 375)

- **Wrong, Kotlin (5):** 022, 058, 064, 075, 149 (winery lists).
- **Wrong, Kotlin leak (4):** 365, 381, 388, 397 (a planned decline that reached Gemma, which described a similar grape).
- **Wrong, Gemma (7):** 028 (answered acidity instead of tannin), 052 and 053 (cellaring advice against "drink young" and no years), 065 (wrong origin), 066 (garbled refusal on origin), 235 (no tannin level or credit) and 345 (invented source name).
- **Partial (21):** 006, 017, 048, 056, 078, 083, 092, 120, 129, 135, 137, 139, 146, 147, 150, 205, 271, 277, 291, 330, 349.
