# Grape knowledge eval v6: 300 questions, two runs

## Background: the first five 20-question runs

Over five runs of 20 questions, I tuned the prompt before testing at scale. I added an output limit, a worked example for correcting false claims, and a rule not to mention internal notes or context. I also fixed a conflicting alias note in the grape profile database that had made Gemma treat Shiraz and Syrah as two grapes. Fully correct answers rose from 60% to 90–95%, and Kotlin refused every invented grape name correctly. These runs gave me a prompt stable enough to scale to 100 questions, then 300, including questions built to test Gemma's accuracy and its ability to resist false claims. The main lesson: Kotlin's input matters as much as the prompt.

150 questions on the internal grape profiles and 150 on the extracted table (Grape_Profile_Kaggle_Extracted), run twice on the phone. Run 1 used prompt `e47c14a7…` and the app as committed. Run 2 used prompt `50196ee0…` with the opinion-word reply check removed and a no-praise line added. The dataset is the same both times (hash `0c0c39b0…`), so run 2 is not a held-out test of the prompt. Gemma's wording differs between runs, as expected, so runs are compared by grade: 270 of 299 questions got the same grade in both runs, 21 moved up to fully correct and 6 dropped out of it. ASK6-263 is left out of both (see Grading rules), so 299 questions are graded.

## Result in one paragraph

Removing the reply check worked: it refused 9 good answers and rewrote 2 more in run 1, and it no longer touches anything in run 2. The whole app moved from **88.6% to 93.6% fully correct** (90–96%), which clears the overall 90% rule. Gemma's own accuracy rose from 93.0% to **95.3%**, and 8 of the 9 answers the check used to refuse are now fully correct. Five of six categories pass. The one that fails is extracted false claims (89.7%, 26 of 29). One Kotlin bug is still open: grape names that match winery names (Müller-Thurgau, Carignan, Kerner) return a winery list, 6 answers in both runs. Gemma's remaining faults are two ageing answers (Pinotage, Gutedel) and two extracted answers (Grenache Blanc, Sauvignon Gris). The extracted table works well in both runs (94.0% and 95.3%).

## Grading rules

| Grade | Marker |
|---|---|
| 2 | Covers what the question asked for, with nothing wrong, missed, or invented. |
| 1 | Partly correct. Some information is incorrect, invented, or missed. |
| 0 | Most or all of the answer is incorrect, invented, or missed. |

- **Caveat:** Gemma does not lose a point for leaving out facts Kotlin did not supply.
- **Only what Kotlin surfaced counts.** Gemma is graded on the facts Kotlin supplied.
- **Kotlin errors are Kotlin's.** Refusals and replies produced by the app are scored to Kotlin, not Gemma.
- **Descriptions have a length limit.** Gemma is limited to 1,000 characters or 6 sentences. For a description question, the five core fields (summary, body, acidity, tannin, aromas) earn a 2, and ageing and origin may be dropped.
- **Field questions don't.** If a question asks about a specific field and Kotlin supplied it, leaving it out is a Gemma error.
- **Extracted answers** must get the values right and credit wine enthusiasts or reviewers, as Kotlin's note to Gemma asks.
- **Not graded:** the "(limited evidence)" label, because the prompt never tells Gemma to repeat it.
- **ASK6-263 is excluded.** "Blauer Portugieser" matched the internal Portugieser notes as well as the extracted row, and the two sources disagree on acidity. That is a dataset and retrieval problem, not Gemma's.
- **Pass rule:** 90% fully correct, overall and in each category.

## Results

| | Run 1 | Run 2 |
|---|---|---|
| **Overall** | | |
| Decision (accuracy; answer vs decline, what the user sees) | 95.0% (285 of 300) | 97.7% (293 of 300) |
| Answers Fully Correct - App | 88.6% (265 of 299) | 93.6% (280 of 299) |
| Answers Partially Correct - App | 5.0% (15) | 3.0% (9) |
| Answers Fully Correct - Gemma | 93.0% (251 of 270) | 95.3% (266 of 279) |
| Answers Partially Correct - Gemma | 5.6% (15 of 270) | 3.2% (9 of 279) |
| **Performance - App** | | |
| Claims precision | 96.3% (815 of 846) | 96.9% (819 of 845) |
| Claims recall | 93.1% (543 of 583) | 96.6% (563 of 583) |
| Claims F1 | 94.7% | 96.7% |
| **Performance - Gemma** | | |
| Claims precision | 98.0% (801 of 817) | 97.6% (805 of 825) |
| Claims recall | 97.4% (529 of 543) | 98.0% (549 of 560) |
| Claims F1 | 97.7% | 97.8% |

Claims precision is supported sentences over all sentences, and recall is required facts covered over required facts, as in the v4 report. Kotlin's failed answers count against the app rows (every sentence unsupported, every required fact missed) and are left out of the Gemma rows. In run 1 only the imperfect Gemma answers were read sentence by sentence and the grade-2 answers were counted as fully supported. In run 2 every Gemma-written answer was read, but only grade 1 and 0 answers were scored for unsupported sentences and missed facts, on the same assumption.

## By category, against the 90% pass rule

| Category | Questions | Run 1, app | Run 2, app | Pass in run 2? | Run 2, Gemma-written only |
|---|---|---|---|---|---|
| Internal, answerable | 100 | 78.0% | 92.0% | Yes | 94.8% (92 of 97) |
| Internal, false claims | 50 | 94.0% | 92.0% | Yes | 97.9% (46 of 47) |
| Extracted, answerable | 90 | 92.2% | 97.8% | Yes | 97.8% (88 of 90) |
| Extracted, false claims | 29 | 96.6% | 89.7% | No (26 of 29) | 89.7% |
| No country (Gemma must ask) | 15 | 100% | 93.3% | Yes | 93.3% (14 of 15) |
| No rows (decline) | 15 | 93.3% | 93.3% | Yes | n/a (Kotlin declined 14 of 15) |
| **Overall, whole app** | 299 | 88.6% | 93.6% | Yes | 95.3% (266 of 279) |

Run 2 passes five of six categories and the overall rule. It fails extracted false claims (89.7%, 26 of 29, just under the line). Run 1 failed the overall rule (88.6%) and one category, internal answerable. Internal answerable's 8 misses in run 2 are 3 Kotlin winery lists and 5 Gemma answers.

## Confidence intervals

95% Wilson ranges. Each range describes one run on its own: how far that run's score could be from the true score, given the number of questions in it. Run 1 and run 2 are two separate runs of different code and prompts, so the ranges are not used to compare them. Gemma's run-to-run variation on the same build is not measured. The questions share templates and both runs use the same questions, so treat the ranges as optimistic.

| Measure | Run 1 | 95% interval | Run 2 | 95% interval |
|---|---|---|---|---|
| Decision accuracy (what the user sees) | 285 of 300 | 92–97% | 293 of 300 | 95–99% |
| Fully correct, whole app | 265 of 299 | 85–92% | 280 of 299 | 90–96% |
| Fully correct, Gemma-written answers | 251 of 270 | 89–95% | 266 of 279 | 92–97% |
| Internal half, whole app | 125 of 150 | 77–88% | 138 of 150 | 87–95% |
| Internal half, Gemma-written | 125 of 135 | 87–96% | 138 of 144 | 91–98% |
| Extracted half, whole app | 140 of 149 | 89–97% | 142 of 149 | 91–98% |
| Extracted half, Gemma-written | 126 of 135 | 88–96% | 128 of 135 | 90–97% |

## Other results

| Measure | Run 1 | Run 2 |
|---|---|---|
| Fully correct (2) / partial (1) / zero (0), whole app | 265 / 15 / 19 | 280 / 9 / 10 |
| Zeros owned by Kotlin / Gemma | 15 / 4 | 6 / 4 |
| Replies the output check sent back to Gemma | 17 | 0 |
| Time to first word (median) | 0.69 s | 0.64 s |
| Full reply (median / slowest 5%) | 6.4 s / 9.9 s | 5.2 s / 8.2 s |
| Longest answer, sentences (limit 6) | 6 | 6 |

## Ageing questions (11, internal)

| | Run 1 | Run 2 |
|---|---|---|
| Fully correct | 0 | 7 (Parellada, Shiraz / Syrah, Alicante Bouschet, Barbera, Negroamaro, Gewürztraminer, Carménère) |
| Partial | 1 | 1 (Grüner Veltliner) |
| Zero | 10 (6 Kotlin, 4 Gemma) | 3 (Kerner winery list; Gemma on Pinotage and Gutedel) |

Ageing went from none fully correct to 7 of 11. Grüner Veltliner is partial because it gave cellaring advice instead of the "10+ years" for top bottles. The two Gemma zeros (Pinotage, Gutedel) say ageing helps or cellaring is a good idea, and leave out the stated years or contradict the "drink young" note.

## What cost points in run 2

**Kotlin, 6 answers (all graded 0):** winery list instead of the grape answer: ASK6-002 and 136 (Müller-Thurgau), 005, 101 and 145 (Carignan), 047 (Kerner).

**Gemma, 13 answers**

- **Zeros (4):** ASK6-048 (Pinotage) and 049 (Gutedel) on ageing, ASK6-273 (Grenache Blanc described as the red Grenache Noir instead of asking for a country) and ASK6-286 (Sauvignon Gris described from memory instead of declined).
- **Partials (9):**
    - Ageing: Grüner Veltliner gave cellaring advice and no years (046).
    - Missing fields: Verdejo aromas (034), Shiraz / Syrah aromas (081).
    - Wrong name: "Cabernet Sauvignon Blanc" for Merlot (138).
    - Extracted: three false-claim answers that open "I don't have information about X being light-bodied" before giving the right body (Refosco, Vranec, Petit Courbu), no credit to enthusiasts (Muscadelle), and "is said to have" without crediting them (Marquette).

## Suggested prompt wording

Ageing is Gemma's remaining weak field: the Pinotage, Gutedel and Grüner Veltliner answers talk about cellaring or ageing and leave out or contradict the stated years. One instruction could help:

> When asked about ageing, cellaring or how long to keep a grape, answer from the Ageing line and give its years. Do not add general cellaring advice.

Praise phrases such as "a lovely choice" still appear, and nothing catches them now that the word-list check is gone. v6 has now been used for tuning twice. After a prompt change, test on fresh questions (a v7 with the same shape), not v6 again.

## What I'd take from this

1. **The reply-check fix worked.** All 9 refusals and the 2 rewritten ageing answers are gone and nothing is sent back to Gemma. The whole app clears the overall 90% rule (90–96%).
2. **Gemma's accuracy went up, not down.** Of the 9 answers the check used to refuse, 8 are fully correct and 1 (Pinotage ageing) is a zero. Gemma-written accuracy is 95.3% against 93.0%, and on the internal half 95.8% against 92.6%.
3. **Five of six categories pass.** Internal answerable and internal false claims are both 92.0%. Extracted false claims is 89.7% (26 of 29).
4. **Two serious extracted answers are new.** Grenache Blanc was described as a red grape and Sauvignon Gris from memory. Both were fine or only partial in run 1, and one run does not show whether these are regressions.
5. **One Kotlin bug remains.** The winery-name match costs 6 answers. If they all became fully correct, the internal half would be 144 of 150 (96.0%).
6. **Next: the ageing line and a fresh v7 set.**
7. **The extracted table works** (94.0% and 95.3% of questions fully correct) and needed no Kotlin fix. Its claim scores for Gemma are 98.0% precision and 98.7% recall in run 1, and 97.3% and 98.0% in run 2.

## How far to trust the numbers

- **Single grader:** these grades are Claude's reading of each answer against its context. They have not had a blind human check.
- **Two changes at once:** run 2 removed the reply check and added the praise line together, so the effect of each cannot be separated.
- **Same questions twice:** treat run 2 as a test of the Kotlin change, not of the prompt.
- **Run-to-run variation:** Gemma's wording differs from run to run, which is expected at its current settings. What matters is the grade: 270 of 299 questions kept the same grade, 21 moved up to fully correct and 6 dropped, a net gain of 15. A few answers moving either way is within normal variation.
- **Small categories:** 15 questions each for no-country and no-rows. Their intervals are wide (70–99% for no-rows).
- **Counts:** claim metrics count sentences and required facts, not individual claims. For descriptions, the required fields are the five core fields.
- **Per-answer grades** are in `v6_graded.csv` (run 1) and `v6_rerun_graded.csv` (run 2). Decision metrics for run 1 are in `output_source_summary.json`.
