# Hedge-fix subset (120 questions): V10 prompt against the edited prompt

Source: `V11_HedgeFix120.jsonl` (120 rows, prompt `80335baf`) against the same 120 questions in `V10_400QNewPrompt.jsonl` (prompt `5f45adfb`). One reader (Claude), same grading rules as V10, first pass, not yet reviewed with the owner. Only these 120 questions were re-run; the other 255 of the 375 were not.

| Group | Questions | V10 fully correct | New prompt fully correct |
|---|---|---|---|
| Internal false claims (101 to 150) | 50 | 32 (64%) | **49 (98%)** |
| External false claims (301 to 350) | 50 | 38 (76%) | **42 (84%)** |
| Other V10 decline openers (14, 25, 56, 66, 210, 256) | 6 | 0 | **4** |
| Controls (one per question type) | 14 | 14 | **14** |
| **All 120** | 120 | 84 (70.0%) | **109 (90.8%)** |

| Check | V10 | New prompt |
|---|---|---|
| Answers that open with "I don't have…", "I'm sorry…" or "No notes were found…" | 17 of 120 | **4 of 120** |
| Answers containing any "I don't have / can't confirm / not sure" phrase | 58 | **14** |
| Garbled opening words | 3 | 0 |
| Wrong answers (grade 0) | 1 | 0 |
| Average answer length | 219 characters | 184 characters |
| Time to first word, median | 0.65 s | 0.64 s |
| Full reply, median | 4.4 s | 3.6 s |

26 answers improved and 1 got worse (ASK7-339: "the context does not specify whether it is low or high"). The 11 answers still not fully correct: 025 ("No notes were found for the specific tannin level of this bottle" before the right answer), 121, 210, 305, 312, 325, 331, 332, 339, 343 and 349.

Fixed by the edit: ASK7-056 and 066 (origin questions, no longer declined), 101, 106 to 108, 111, 113, 118, 122, 124, 128, 129, 131 to 133, 137, 144, 149 (internal false claims), 256, 301, 326, 328, 346 and 347.

Still failing: the "I don't have specific information…" openers on questions that use a longer or different grape name than the data (210, 312, 343), and four external false-claim answers that say they cannot confirm or deny (331, 332, 339, 349).

## Merged set: V10 with the 120 replaced

`V10_with_HedgeFix120_merged.jsonl` has all 400 rows. The 120 questions of the subset use the new-prompt answers (`merged_from` = V11_HedgeFix120, prompt `80335baf`); the other 280 are the V10 rows (prompt `5f45adfb`). **This is a hybrid, not a single run.** The 255 other in-scope answers were not re-run on the new prompt.

| | V10 | Merged |
|---|---|---|
| Fully correct, app | 84.8% (318 of 375) | **91.5% (343 of 375)** |
| Partially correct, app | 13.6% (51) | 7.2% (27) |
| Wrong, app | 1.6% (6) | 1.3% (5) |
| Fully correct, Gemma | 81.0% (243 of 300) | 89.3% (268 of 300) |

| Category | V10 | Merged |
|---|---|---|
| Internal, answerable | 81.0% | 84.0% |
| Internal, false claims | 64.0% | 98.0% |
| Internal, no data | 100% | 100% |
| External, answerable | 92.0% | 93.0% |
| External, false claims | 76.0% | 84.0% |
| External, no data | 100% | 100% |

Claims precision and recall were not recomputed for the merged set.

## Merged set, updated with the prompt-review subset

`V10_merged_latest.jsonl`: 265 rows from V10 (prompt `5f45adfb`), 102 from the hedge-fix subset (prompt `80335baf`) and 33 from the prompt-review subset (prompt `27051afa`; `V12_PromptReview33.jsonl`). A hybrid of three prompts, not one run. Owner rulings applied (ASK7-037, 051, 053, 055, 092 on the older answers, since replaced).

| | Merged (previous) | Merged (updated) |
|---|---|---|
| Fully correct, app | 91.5% (343) | **94.1% (353 of 375)** |
| Partially correct, app | 7.2% (27) | 4.8% (18) |
| Wrong, app | 1.3% (5) | 1.1% (4) |
| Fully correct, Gemma | 89.3% | 92.7% (278 of 300) |
| Precision | 95.7% | 97.0% (744 of 767) |
| Recall, Gemma / app | 98.9% / 99.0% | 99.3% / 99.4% |
| F1, Gemma / app | 97.3% / 97.3% | 98.1% / 98.2% |

By category: internal answerable 94%, internal false claims 98%, internal no data 100%, external answerable 93%, external false claims 84%, external no data 100%.

The 4 wrong: ASK7-015, 028 (acidity and tannin aliases not built), 241 and 250 (acidity not given for Romorantin and Prieto Picudo).
