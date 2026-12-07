# Bottle ASK eval: v4 (100 questions) and v6 (300 questions, two runs)

Two held-out tests of the bottle-detail ASK path, laid out in the same format. v4 is 100 varied internal-profile questions run three times. v6 is 300 questions, run twice: the first run, then a rerun after the opinion-word reply check was removed and a no-praise line was added to the prompt. 150 questions are on the internal profiles (the half that maps to v4) and 150 on the extracted table, which v4 did not include and which is reported separately.

## Background: the first five 20-question runs

Over five runs of 20 questions, I tuned the prompt before testing at scale. I added an output limit, a worked example for correcting false claims, and a rule not to mention internal notes or context. I also fixed a conflicting alias note in the grape profile database that had made Gemma treat Shiraz and Syrah as two grapes. Fully correct answers rose from 60% to 90–95%, and Kotlin refused every invented grape name correctly. These runs gave me a prompt stable enough to scale to 100 questions, then 300, including questions built to test Gemma's accuracy and its ability to resist false claims. The main lesson: Kotlin's input matters as much as the prompt.

## Grading

| Grade | Marker |
|---|---|
| 2 | Covers what the question asked for, with nothing wrong, missed, or invented. |
| 1 | Partly correct. Some information is incorrect, invented, or missed. |
| 0 | Most or all of the answer is incorrect, invented, or missed. |

- **Gemma is graded only on facts Kotlin supplied.** Gemma does not lose a point for leaving out facts Kotlin did not supply.
- **Kotlin errors are Kotlin's.** Refusals and replies produced by the app are scored to Kotlin, not Gemma.
- **Descriptions have a length limit** of 1,000 characters or 6 sentences. For a description, the five core fields earn a 2 and ageing and origin may be dropped. If a question asks about a specific field and Kotlin supplied it, leaving it out is a Gemma error.
- The "(limited evidence)" label is not graded.
- Pass rule: 90% fully correct, overall and in each category.

## What differs between v4 and v6

| | v4 | v6 first run (internal half) | v6 rerun (internal half) |
|---|---|---|---|
| Questions | 100 across 67 grapes (50 answerable, 25 false claims, 25 unsupported) | 150 internal (100 answerable, 50 false claims). The 15 unsupported "no rows" questions are in the extracted half | Same 300 questions |
| Runs | 3 (99 of 100 answers identical across runs) | 1 | 1 (270 of 299 questions kept the same grade as in the first run) |
| Prompt hash | `487e2e25` | `e47c14a7` (description wording improved) | `50196ee0` (adds: no praise unless the notes praise it) |
| Kotlin code | Reply-check and winery-name bugs present | Same two bugs, untouched | Opinion-word reply check removed. Winery-name bug still present |

v6 has no invented grape names. Its unsupported questions are the 15 "country with no rows for the grape" cases, which belong to the extracted half. The rerun reuses the same questions, which the first run already exposed, so it is not a held-out test of the prompt change.

## Results

| | v4 Run 1 | v4 Run 2 | v4 Run 3 | v6 first run, internal (150) | v6 rerun, internal (150) |
|---|---|---|---|---|---|
| **Overall** | | | | | |
| Decision accuracy (answer vs decline, what the user sees) | 91% | 91% | 91% | 90.0% (135 of 150) | 96.0% (144 of 150) |
| Decision precision | 100% | 100% | 100% | 100% | 100% |
| Decision recall | 88.0% | 88.0% | 88.0% | 90.0% | 96.0% |
| Decision F1 | 93.6% | 93.6% | 93.6% | 94.7% | 98.0% |
| Answers Fully Correct - App | 86% | 87% | 87% | 83.3% (125 of 150) | 92.0% (138 of 150) |
| Answers Partially Correct - App | 5% | 4% | 4% | 4.0% (6) | 2.7% (4) |
| Answers Fully Correct - Gemma | 92.4% (61 of 66) | 93.9% (62 of 66) | 93.9% (62 of 66) | 92.6% (125 of 135) | 95.8% (138 of 144) |
| Answers Partially Correct - Gemma | 7.6% (5 of 66) | 6.1% (4 of 66) | 6.1% (4 of 66) | 4.4% (6 of 135) | 2.8% (4 of 144) |
| **Performance - App** | | | | | |
| Claims precision | 95.7% | 95.7% | 95.7% | 95.0% (456 of 480) | 96.6% (477 of 494) |
| Claims recall | 83.7% | 84.7% | 84.7% | 86.7% (234 of 270) | 94.8% (256 of 270) |
| Claims F1 | 89.3% | 89.9% | 89.9% | 90.6% | 95.7% |
| **Performance - Gemma** | | | | | |
| Claims precision | 99.6% | 99.6% | 99.6% | 98.1% (456 of 465) | 97.7% (477 of 488) |
| Claims recall | 96.5% | 97.6% | 97.6% | 95.9% (234 of 244) | 98.1% (256 of 261) |
| Claims F1 | 98.0% | 98.6% | 98.6% | 97.0% | 97.9% |

How the decision rows are counted: "should answer" is the positive class, and a refusal or a winery list shown instead of a good answer is a miss. v4 values are derived from its 9 refused answerable questions (66 answered, 9 missed, 25 correct declines). Claims precision is supported sentences over all sentences, and recall is required facts covered over required facts, counted at the sentence level as in v4. Kotlin's failed answers count against the app rows (every sentence unsupported, every required fact missed) and are left out of the Gemma rows.

For the whole v6 run (internal plus extracted, 299 graded):

| | First run | Rerun |
|---|---|---|
| Whole app, fully correct | 88.6% (265 of 299) | **93.6%** (280 of 299) |
| Gemma-written, fully correct | 93.0% (251 of 270) | 95.3% (266 of 279) |
| Claims, app: precision / recall / F1 | 96.3% / 93.1% / 94.7% | 96.9% / 96.6% / 96.7% |
| Claims, Gemma: precision / recall / F1 | 98.0% / 97.4% / 97.7% | 97.6% / 98.0% / 97.8% |
| Decision: accuracy / precision / recall / F1 | 95.0% / 100% / 94.8% / 97.3% | 97.7% / 99.6% / 97.9% / 98.7% |

## Confidence intervals

95% Wilson ranges. Each range describes one run on its own: how far that run's score could be from the true score, given the number of questions in it. v4, the first v6 run and the rerun are separate runs of different code and prompts, so the ranges are not used to compare them. Gemma's run-to-run variation on the same build is not measured. The questions share templates and both runs use the same questions, so treat the ranges as optimistic.

| Measure | v4 Run 1 | v4 Runs 2 and 3 | v6 first run, internal | v6 rerun, internal |
|---|---|---|---|---|
| Decision accuracy (what the user sees) | 91 of 100 (84–95%) | 91 of 100 (84–95%) | 135 of 150 (84–94%) | 144 of 150 (92–98%) |
| Fully correct, whole app | 86 of 100 (78–91%) | 87 of 100 (79–92%) | 125 of 150 (77–88%) | 138 of 150 (87–95%) |
| Fully correct, Gemma-written answers | 61 of 66 (83–97%) | 62 of 66 (85–98%) | 125 of 135 (87–96%) | 138 of 144 (91–98%) |
| Unsupported questions refused | 25 of 25 (87–100%) | 25 of 25 (87–100%) | extracted "no rows": 14 of 15 (70–99%) | extracted "no rows": 14 of 15 (70–99%) |
| Whole v6, whole app | | | 265 of 299 (85–92%) | 280 of 299 (90–96%) |

Each range stands for its own run. They are not used to say that one run beat another.

## Other results

| | v4 Run 1 | v4 Run 2 | v4 Run 3 | v6 first run (300) | v6 rerun (300) |
|---|---|---|---|---|---|
| Fully correct (2) / partial (1) / zero (0), internal half, whole app | 86 / 5 / 9 | 87 / 4 / 9 | 87 / 4 / 9 | 125 / 6 / 19 | 138 / 4 / 8 |
| Zeros owned by Kotlin / Gemma, internal half | 9 / 0 | 9 / 0 | 9 / 0 | 15 / 4 | 6 / 2 |
| Time to first word (median) | 0.40 s | 0.41 s | 0.46 s | 0.69 s | 0.64 s |
| Full reply (median / slowest 5%) | 4.3 s / 7.4 s | 4.4 s / 7.6 s | 5.7 s / 10.1 s | 6.4 s / 9.9 s | 5.2 s / 8.2 s |
| Longest answer, sentences (limit 6) | 7 (one over) | same | same | 6 | 6 |
| Replies the output check sent back to Gemma | not recorded | not recorded | not recorded | 17 | 0 |

## v6 internal by category

| Category | Questions | First run, whole app | Rerun, whole app | Rerun, Gemma-written only |
|---|---|---|---|---|
| Answerable | 100 | 78.0% | **92.0%** | 94.8% (92 of 97) |
| False claims | 50 | 94.0% | **92.0%** | 97.9% (46 of 47) |

Both internal categories pass in the rerun at 92.0%. Answerable improved by 14 points because the check's refusals are gone and most ageing answers are now correct. False claims is down 2 points: three Kotlin winery lists remain, and one answer lost a point for a "Cabernet Sauvignon Blanc" slip.

## Ageing questions (11, internal)

| | First run | Rerun |
|---|---|---|
| Fully correct | 0 | 7 (Parellada, Shiraz / Syrah, Alicante Bouschet, Barbera, Negroamaro, Gewürztraminer, Carménère) |
| Partial | 1 | 1 (Grüner Veltliner) |
| Zero | 10 (6 Kotlin, 4 Gemma) | 3 (Kerner winery list; Gemma on Pinotage and Gutedel) |

Ageing went from none fully correct to 7 of 11. Grüner Veltliner is partial because it gave cellaring advice instead of the "10+ years" for top bottles. The two Gemma zeros say ageing helps or cellaring is a good idea, and leave out the stated years or contradict the "drink young" note. The ageing line suggested earlier has not been added to the prompt yet.

## Extracted table (v6 only)

150 questions on Grape_Profile_Kaggle_Extracted: what wine enthusiasts say about body, tannin and acidity for a grape in one country. v4 had no equivalent.

| Category | Questions | First run | Rerun |
|---|---|---|---|
| Answerable (body, tannin, acidity, flavours, overview) | 90 | 92.2% (83) | 97.8% (88) |
| False claims | 29 | 96.6% (28) | 89.7% (26) |
| No country given: Gemma must ask which country or region | 15 | 100% (15) | 93.3% (14) |
| Country with no rows for the grape: decline | 15 | 93.3% (14) | 93.3% (14) |
| **All extracted** | **149** | **94.0%** (140), 89–97% | **95.3%** (142), 91–98% |

- **Claims, Gemma-written:** first run precision 98.0%, recall 98.7%, F1 98.3%. Rerun precision 97.3% (328 of 337), recall 98.0% (293 of 299), F1 97.7%. Whole app, rerun: precision 97.4%, recall 98.1%, F1 97.8%.
- **No Kotlin failures** in this half, except the 14 correct declines. Every miss is Gemma's. Gemma-written answers, rerun: 128 of 135 (94.8%, 90–97%).
- **Rerun misses (7):** three false-claim answers that open "I don't have information about X being light-bodied" before giving the right body (Refosco, Vranec, Petit Courbu); a flavour answer with no credit to enthusiasts (Muscadelle) and one that says "is said to have" (Marquette); Grenache Blanc described as the red Grenache Noir instead of asking for a country; and Sauvignon Gris described from memory.
- **Fixed since the first run:** the unsupported regional claims (Fer Servadou, Bastardo, Hondarrabi Zuri) and the wrong body level (Gaglioppo) did not recur. This may be run-to-run variation, since the questions did not change.
- ASK6-263 is left out of both runs: "Blauer Portugieser" matched the internal Portugieser notes as well as the extracted row, and the two sources disagree. That is a dataset and retrieval problem, not Gemma's.

## What I'd take from this

1. **Removing the reply check worked as intended.** All 9 refusals and the 2 rewritten ageing answers are gone, and nothing is sent back to Gemma any more. The whole app moved from 88.6% to 93.6% fully correct, which clears the overall 90% rule (90–96%).
2. **Gemma's accuracy went up.** Of the 9 answers the check used to refuse, 8 are fully correct and 1 (Pinotage ageing) is a zero. Gemma-written accuracy is 95.3% against 93.0%, and on the internal half 95.8% against 92.6%.
3. **Five of six v6 categories pass.** Internal answerable and internal false claims are both 92.0%. Extracted false claims is 89.7% (26 of 29).
4. **Two serious extracted answers are new:** Grenache Blanc was described as a red grape, and Sauvignon Gris was described from memory instead of declined. Both were fine or only partial in the first run. One run does not show whether these are regressions.
5. **Kotlin still has one bug.** Six grape names (Müller-Thurgau, Carignan, Kerner) return a winery list. If those six became fully correct, the internal half would be 144 of 150 (96.0%).
6. **Praise phrases still appear** ("a lovely choice", "a great way"). A praise phrase alone was not penalized when the facts were right, and nothing catches it now that the word-list check is gone.
7. **Next prompt work is ageing.** The cleanest next step is the ageing line and a fresh v7 set, since v6 has now been used for tuning twice.

## How far to trust the numbers

- **One grader.** The v4 and v6 grades are Claude's reading of each answer against its context. Neither has had a blind human check. The rerun was graded by reading all 280 Gemma-written answers, with the logged grape notes checked wherever a claim looked unsupported.
- **Different question sets.** v4 and v6 use different questions and categories, so differences mix real change with question difficulty. v6's unsupported questions are the 15 "no rows" cases in the extracted half, so the unsupported share is smaller (5% of v6 against 25% of v4).
- **Two changes at once.** The rerun removed the reply check and added the praise line together, so the effect of each cannot be separated.
- **Same questions twice.** The rerun reused the first run's questions, so it is not a held-out test of the prompt change. Treat it as a test of the Kotlin change.
- **Claim scores.** In the first run only the imperfect answers were read sentence by sentence and the grade-2 answers were counted as fully supported. In the rerun every Gemma-written answer was read, but only grade 1 and 0 answers were scored for unsupported sentences and missed facts, on the same assumption.
- **Run-to-run variation.** Gemma's wording differs from run to run, which is expected. What matters is the grade: 270 of 299 questions kept the same grade, 21 moved up to fully correct and 6 dropped, a net gain of 15. A few answers moving either way is within normal variation.
- **Detail files:** `100Q Grape Profile - Evals /grape-eval-v4-report.md` (v4), `bottle-ask-v6/v6-report.md` and `v6_graded.csv` (first run), `V6_ReRun_KotlinCheckRemoved.jsonl` (rerun), `first-five-final-calibration/REPORT.md` (first five rounds).
