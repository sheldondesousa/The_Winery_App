# Aggregate: v4 (3 runs), v6 run 1, v6 run 2

v4 is the average of its three runs. The three runs gave almost the same grades, so the sample size is not tripled. v6 run 1 is `V6_300.jsonl` (prompt `e47c14a7`). v6 run 2 is `V6_ReRun_KotlinCheckRemoved.jsonl` (prompt `50196ee0`, opinion-word reply check removed, no-praise line added).

## Internal profiles (the part that maps to v4)

| | v4 (3 runs, 100 questions) | v6 run 1 (150) | v6 run 2 (150) |
|---|---|---|---|
| Decision accuracy | 91% | 90.0% | 96.0% |
| Decision precision / recall / F1 | 100% / 88.0% / 93.6% | 100% / 90.0% / 94.7% | 100% / 96.0% / 98.0% |
| Fully correct, app | 86.7% (79–92%) | 83.3% (77–88%) | 92.0% (87–95%) |
| Partially correct, app | 4.3% | 4.0% | 2.7% |
| Fully correct, Gemma-written | 93.4% (85–98%) | 92.6% (87–96%) | 95.8% (91–98%) |
| Partially correct, Gemma-written | 6.6% | 4.4% | 2.8% |
| Claims, app: precision / recall / F1 | 95.7% / 84.4% / 89.7% | 95.0% / 86.7% / 90.6% | 96.6% / 94.8% / 95.7% |
| Claims, Gemma: precision / recall / F1 | 99.6% / 97.2% / 98.4% | 98.1% / 95.9% / 97.0% | 97.7% / 98.1% / 97.9% |

## Whole v6, internal plus extracted (299 graded)

| | v6 run 1 | v6 run 2 |
|---|---|---|
| Fully correct, app | 88.6% (85–92%) | 93.6% (90–96%) |
| Fully correct, Gemma-written | 93.0% (89–95%) | 95.3% (92–97%) |
| Decision accuracy | 95.0% | 97.7% |
| Claims, app: precision / recall / F1 | 96.3% / 93.1% / 94.7% | 96.9% / 96.6% / 96.7% |
| Claims, Gemma: precision / recall / F1 | 98.0% / 97.4% / 97.7% | 97.6% / 98.0% / 97.8% |

## Notes

- Intervals are 95% Wilson ranges. Each describes one run on its own and is not used to compare runs. v4's use 100 questions (66 for Gemma-written) because its runs repeat each other.
- v6 run 2 is higher than run 1 on the whole app (88.6% to 93.6%). The two runs used different code and prompts, so they are compared by grade, not by interval.
- v6 run 2 reused run 1's questions and changed two things at once (the check removal and the no-praise line), so it is not a held-out test of the prompt.
- Grades are one grader's reading (Claude). No blind human check on v4 or v6.
- Gemma's own accuracy rose in v6 run 2: 8 of the 9 answers the reply check used to refuse are fully correct.
