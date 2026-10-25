# V10 (updated prompt + Kotlin fixes) compared with v7, v8 and v9

Source: `V10_400QNewPrompt.jsonl` (400 rows, one run, prompt `5f45adfb`, same 400 questions). Same scope as before: 375 questions, with ASK7-151 to 175 left out. Built from commit `e63d032` (grape-name fix, grape-not-winery fix, short winery names, ageing hint, new prompt and reminder).

How this was scored: counts under Retrieval, Conveyed and Data Errors come from the run file. Relevancy grades and claims were graded by one reader (Claude), first pass, **not yet reviewed with the owner**, using the v7 rubric (2 = fully correct, 1 = partly correct, 0 = wrong). Rule used throughout, so that V10 is graded consistently: a right value followed by a hedge scoped to "this particular bottle" is fully correct; a right value that opens with "I don't have that information" or ends with "I can't confirm or deny your statement" is partial; a garbled opening word is partial; an unsupported flourish ("rich and sweet profile") is partial. The four planned declines that used to leak (365, 381, 388, 397) now decline in Kotlin and count as correct; the harness still marks them FAIL because the dataset flags them as expected Gemma answers.

| | v7 | v8 | v9 | v10 |
|---|---|---|---|---|
| **Retrieval** | | | | |
| Context added, out of 300 Gemma-expected | 100% | 100% | 100% | 100% (300 of 300) |
| **Conveyed** | | | | |
| Answered when an answer was expected | 100% | 100% | 100% | 100% (300 of 300) |
| Declined when a decline was expected | 94.7% (71/75) | 94.7% | 94.7% | **100% (75 of 75)** |
| **Data Errors** | | | | |
| Code surfaced incorrect info | 1.7% (5/300) | 1.7% | 1.7% | **0% (0 of 300)** |
| Code error | 5.3% (4/75) | 5.3% | 5.3% | **0% (0 of 75)** |
| Code wrongly declined | 0% | 0% | 0% | 0% |
| **Relevancy to questions** | | | | |
| Answers fully correct, app | 93.6% (351/375) | 90.1% (338) | 86.1% (323) | 84.8% (318 of 375) |
| Answers partially correct, app | 3.5% (13) | 5.6% (21) | 9.3% (35) | 13.6% (51) |
| Answers wrong, app | 2.9% (11) | 4.3% (16) | 4.5% (17) | **1.6% (6)** |
| Answers fully correct, Gemma | 94.2% (278/295) | 90.5% (267) | 85.4% (252) | 81.0% (243 of 300) |
| Answers partially correct, Gemma | 4.4% (13) | 7.1% (21) | 11.9% (35) | 17.0% (51) |
| Answers wrong, Gemma | 1.4% (4) | 2.4% (7) | 2.7% (8) | 2.0% (6) |
| **Performance** | | | | |
| Claims precision, app and Gemma | 94.1% / 95.1% | 92.5% / 95.1% | 91.0% / 93.3% | 92.6% (711 of 768) |
| Claims recall, app | 97.5% | 96.4% | 97.6% | 99.0% (787 of 795) |
| Claims recall, Gemma | 98.6% | 97.9% | 98.7% | 98.9% (708 of 716) |
| Claims F1, Gemma | 96.8% | 96.5% | 96.0% | 95.6% |

The 6 wrong answers: ASK7-015 and 016 (sharp or soft: no acidity value), 028 (grippy: no tannin answer), 056 (Grenache: false decline on origin), 065 (Alicante Bouschet: Portugal, not France), 241 and 250 (Romorantin and Prieto Picudo acidity: not given). V9 had 17 wrongs; 9 of them were the Kotlin errors now fixed.

## 95% Wilson intervals

| Result | v9 | v10 |
|---|---|---|
| Fully correct, app | 82.3% to 89.3% | 80.8% to 88.1% |
| Fully correct, Gemma | 80.9% to 89.0% | 76.2% to 85.0% |
| Claims precision | 91.3% to 95.0% | 90.5% to 94.2% |
| Claims recall, Gemma | 97.6% to 99.3% | 97.8% to 99.4% |

## By category, against the 90% pass rule

| Category | Questions | v7 | v8 | v9 | v10 |
|---|---|---|---|---|---|
| Internal, answerable | 100 | 87.0% | 84.0% | 76.0% | 81.0% |
| Internal, false claims | 50 | 92.0% | 82.0% | 90.0% | **64.0%** |
| Internal, no data (invented grape) | 25 | 100% | 100% | 100% | 100% |
| External, answerable | 100 | 98.0% | 95.0% | 93.0% | 92.0% |
| External, false claims | 50 | 94.0% | 94.0% | 76.0% | 76.0% |
| External, no data (country with no rows) | 50 | 96.0% | 92.0% | 92.0% | **100%** |
| Overall | 375 | 93.6% | 90.1% | 86.1% | 84.8% |

## Latency (Gemma replies, 300 in v10)

| Measure | v9 | v10 |
|---|---|---|
| Time to first word, median / average | 0.69 s / 0.62 s | 0.65 s / 0.68 s |
| Full reply, median / slowest 5% / average | 4.2 s / 7.4 s / 4.35 s | 4.4 s / 7.2 s / 4.59 s |
| Kotlin reply, median | 0.014 s | 0.013 s |
| Average Gemma answer length | 197 characters | 213 characters |

## What changed

| Check | v9 | v10 |
|---|---|---|
| Kotlin wrote the answer itself (winery lists) | 5 | 0 |
| Planned declines that reached Gemma | 4 | 0 |
| Extracted answers without enthusiast credit | 3 | 0 |
| Answers that open with "I don't have that information / I'm sorry, I don't have…" | 2 | 17 |
| Garbled opening words ("I Cortese", "I belum have", "Yes siraf") | 0 | 3 (ASK7-049, 121, 133) |
| Ageing questions fully correct (045 to 055) | 6 of 11 | 5 of 11 |

## What the run shows

- **The Kotlin fixes worked.** Kotlin errors dropped from 9 to 0, and the external no-data category rose from 92% to 100%. The five winery-list questions (022, 058, 064, 075, 149) now reach Gemma and are answered correctly (064 now says Priorat, Spain).
- **The prompt change made false-claim answers worse.** Internal false claims fell from 90% to 64%. The new "Say, 'I don't have that information'" line, together with the reminder, makes Gemma open with "No, I don't have that information…" and then give the right value (ASK7-101, 106, 107, 108, 111, 113, 121, 124, 128, 129, 131, 132, 137, 144). It also now says "Yes" to a false claim once (122). Answers that open with a decline went from 2 to 17.
- **Ageing did not improve.** The hint was sent, but 045, 048, 049, 051, 053 and 055 add unsupported advice ("develops beautifully over time", "cellaring is a good idea") around the right years.
- **Everyday-word misses remain** (015, 016, 028, 241, 250).
