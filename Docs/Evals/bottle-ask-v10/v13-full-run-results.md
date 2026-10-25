# V13: full 400-question run on prompt 27051afa

Source: `V13_400Q_Prompt27051afa.jsonl` (400 rows, one run, prompt `27051afa`, commit `ad2306d`). Same 375 in-scope questions as V7 to V10 (ASK7-151 to 175 left out). One reader (Claude), first pass, not reviewed with the owner. Grades for the 33 questions that were also in the prompt-review run reuse those grades (32 of the 33 answers are word for word identical).

| | V7 | V8 | V9 | V10 merged (hybrid) | V13 (single run) |
|---|---|---|---|---|---|
| Declined when expected | 94.7% | 94.7% | 94.7% | 100% | 100% (75/75) |
| Code surfaced incorrect info | 1.7% | 1.7% | 1.7% | 0% | 0% |
| Code error | 5.3% | 5.3% | 5.3% | 0% | 0% |
| Fully correct (accuracy), app | 93.6% (351) | 90.1% (338) | 86.1% (323) | 94.1% (353) | **97.1% (364 of 375)** |
| Partially correct, app | 3.5% (13) | 5.6% (21) | 9.3% (35) | 4.8% (18) | 2.4% (9) |
| Wrong, app | 2.9% (11) | 4.3% (16) | 4.5% (17) | 1.1% (4) | 0.5% (2) |
| Fully correct, Gemma | 94.2% | 90.5% | 85.4% | 92.7% | 96.3% (289 of 300) |
| Precision | 94.1% | 92.5% | 91.0% | 97.0% | 98.3% (686 of 698) |
| Recall, app | 97.5% | 96.4% | 97.6% | 99.4% | 99.7% (793 of 795) |
| F1, app | 95.7% | 94.4% | 94.2% | 98.2% | 99.0% |

95% Wilson interval for accuracy: 94.8% to 98.4%.

| Category | V7 | V8 | V9 | V10 merged | V13 |
|---|---|---|---|---|---|
| Internal, answerable | 87.0% | 84.0% | 76.0% | 94.0% | 94.0% |
| Internal, false claims | 92.0% | 82.0% | 90.0% | 98.0% | 100% |
| Internal, no data | 100% | 100% | 100% | 100% | 100% |
| External, answerable | 98.0% | 95.0% | 93.0% | 93.0% | 99.0% |
| External, false claims | 94.0% | 94.0% | 76.0% | 84.0% | 92.0% |
| External, no data | 96.0% | 92.0% | 92.0% | 100% | 100% |

Not fully correct (11): ASK7-015, 028 (wrong: acidity and tannin aliases not built); 006, 012, 049, 056, 273, 301, 312, 331, 340 (partial).

Caution: the prompt lines on "None", origin and "say each fact once", and the disagree-first example, were written from failures on these same questions. The example in the prompt ("Is Grüner Veltliner very full-bodied?") is ASK7-101. This set is no longer a held-out test of the prompt.
