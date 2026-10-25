| | v7 Run 1 |
|---|---|
| **Retrieval** | |
| Context added to the prompt, out of the 300 questions Gemma was expected to write | 100% (300 of 300) |
| **Conveyed** | |
| Answered when an answer was expected | 100% (300 of 300) |
| Declined when a decline was expected | 94.7% (71 of 75) |
| **Data Errors** | |
| Code surfaced incorrect info | 1.7% (5 of 300) |
| Code error | 5.3% (4 of 75) |
| Code wrongly declined (reply check removed) | 0% (0 of 300) |
| **Relevancy** | |
| Answers fully correct, app | 93.6% (351 of 375) |
| Answers partially correct, app | 3.5% (13) |
| Answers wrong, app | 2.9% (11) |
| Answers fully correct, Gemma | 94.2% (278 of 295) |
| Answers partially correct, Gemma | 4.4% (13 of 295) |
| Answers wrong, Gemma | 1.4% (4 of 295) |
| **Performance - Overall App** | |
| Claims precision | 94.1% (760 of 808) |
| Claims recall | 97.5% (775 of 795) |
| Claims F1 | 95.7% |
| **Performance - Gemma** | |
| Claims precision | 95.1% (752 of 791) |
| Claims recall | 98.6% (700 of 710) |
| Claims F1 | 96.8% |

**Response times, Gemma replies only (299 replies in v7)**

| Measure | v6 Run 1 | v6 Run 2 | v7 Run 1 |
|---|---|---|---|
| Time to first word, median | 0.69 s | 0.64 s | 0.71 s |
| Time to first word, average | not in the v6 notes | not in the v6 notes | 0.63 s |
| Time to first word, most common range | not in the v6 notes | not in the v6 notes | 0.4 to 0.5 s |
| Full reply, median / slowest 5% | 6.4 s / 9.9 s | 5.2 s / 8.2 s | 4.9 s / 7.3 s |
| Full reply, average | not in the v6 notes | not in the v6 notes | 5.15 s |
| Full reply, most common range | not in the v6 notes | not in the v6 notes | 4 to 5 s |

**Response times, Kotlin replies only (76 replies in v7: 71 planned declines and 5 winery lists)**

| Measure | v7 Run 1 |
|---|---|
| Time to first word | not recorded (Gemma is not called) |
| Full reply, median / slowest 5% | 0.015 s / 0.044 s |
| Full reply, average | 0.028 s |
| Full reply, most common range | 0.01 to 0.02 s |

**95% Wilson confidence intervals**

| | Result | 95% interval |
|---|---|---|
| Retrieval | 100% (300 of 300) | 98.7% to 100% |
| Answered when an answer was expected | 100% (300 of 300) | 98.7% to 100% |
| Declined when a decline was expected | 94.7% (71 of 75) | 87.1% to 97.9% |
| Code surfaced incorrect info | 1.7% (5 of 300) | 0.7% to 3.8% |
| Code error | 5.3% (4 of 75) | 2.1% to 12.9% |
| Code wrongly declined | 0% (0 of 300) | 0% to 1.3% |
| Answers fully correct, app | 93.6% (351 of 375) | 90.7% to 95.7% |
| Answers partially correct, app | 3.5% (13 of 375) | 2.0% to 5.8% |
| Answers wrong, app | 2.9% (11 of 375) | 1.6% to 5.2% |
| Answers fully correct, Gemma | 94.2% (278 of 295) | 91.0% to 96.4% |
| Answers partially correct, Gemma | 4.4% (13 of 295) | 2.6% to 7.4% |
| Answers wrong, Gemma | 1.4% (4 of 295) | 0.5% to 3.4% |
| Claims precision, app | 94.1% (760 of 808) | 92.2% to 95.5% |
| Claims recall, app | 97.5% (775 of 795) | 96.1% to 98.4% |
| Claims precision, Gemma | 95.1% (752 of 791) | 93.3% to 96.4% |
| Claims recall, Gemma | 98.6% (700 of 710) | 97.4% to 99.2% |

![95% Wilson confidence intervals](v7-wilson-intervals.svg)

**By category, against the 90% pass rule (app, fully correct)**

| Category | Questions | Fully correct | Pass? |
|---|---|---|---|
| Internal, answerable | 100 | 87.0% | No |
| Internal, false claims | 50 | 92.0% | Yes |
| Internal, no data (invented grape) | 25 | 100% | Yes |
| External, answerable | 100 | 98.0% | Yes |
| External, false claims | 50 | 94.0% | Yes |
| External, no data (country with no rows) | 50 | 96.0% | Yes |
| **Overall** | **375** | **93.6%** | **Yes** |

**Break-up of the 375 questions**

| Half | Type | Questions | Expected to be written by |
|---|---|---|---|
| Internal | Answerable | 100 | Gemma |
| Internal | False claim | 50 | Gemma |
| Internal | No data (invented grape) | 25 | Kotlin (decline) |
| External | Answerable | 100 | Gemma |
| External | False claim | 50 | Gemma |
| External | No data (country with no rows) | 50 | Kotlin (decline) |
| **Total** | | **375** | **Gemma 300, Kotlin 75** |

How this was scored:
- The 25 "detail the notes lack" questions (ASK7-151 to 175) are taken out of this run. Gemma's prompt does not tell it to decline questions the notes don't cover, so it is not penalised. The prompt will be updated and only these 25 re-run. This table covers the other 375.
- Gemma-expected is 300: the 200 answerable and 100 false-claim questions. Kotlin-expected is the 75 planned declines (25 invented grapes and 50 countries with no rows).
- Code surfaced incorrect info is 5: the winery lists (ASK7-022, 058, 064, 075, 149), where Kotlin replied itself and Gemma was never called. They are left out of the Gemma rows. ASK7-277 and 314, where Kotlin added a second grape's facts, stay with Gemma, graded partial: Gemma was never prompted on what to do in that case.
- Code error is 4: ASK7-365, 381, 388 and 397 were planned Kotlin declines. Kotlin matched each grape name loosely to a similar grape (Malvasia, Portugieser, Malvasia, Tempranillo), so one block of notes was real and the "no notes found" block did not trigger the decline. The notes went to Gemma together with a "no notes found" line, so Gemma was never supposed to answer. This is a leak from Kotlin, not Gemma's error. They are left out of the Gemma rows, which use 295, and they do not count as Kotlin declines. In the app rows, 365 and 388 are fully correct (Gemma said it had no specific information) and 381 and 397 are wrong (Gemma described the similar grape as the one asked about).
- Relevancy grades, claims precision and claims recall come from an LLM judge: eight Sonnet judges, 50 answers each, using a written rubric and judging only from the context Gemma was given. The judge's grades were then reviewed by hand case by case: 205, 365, 388 and 17 of the 31 judge-partial answers were set to fully correct, and one (ASK7-150) was set to wrong. On the sentences the judge called unsupported in answers you set to fully correct, the count was dropped from the false positives. Misspelt grape names (ASK7-032, 092) are graded partial but are not counted as false positives. Retrieval, Conveyed and Data Errors are counted from the run file.
- Precision counts supported sentences over supported plus unsupported ones. Generic definitions, offers to help and decline sentences are neutral and not counted. Recall counts required facts conveyed, including the decline itself on the no-data questions.
- "Limited evidence" was not required in an answer, following v6 practice.
