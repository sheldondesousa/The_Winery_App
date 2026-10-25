# Bottle-detail ASK: evaluation process, results and lessons

Prepared 17 October 2026. Covers five completed runs of the original 20-question dataset, the subsequent grading revisions, and preparation of a newly worded dataset. This is a development case study, not a statistically validated benchmark.

## Outcome

The recorded runs show progress in correcting false claims, remaining close to supplied facts and using a friendly tone. Round 4 was the strongest full run under the earlier meaning-based evaluation: 19 of 20 core responses were correct, and all five false claims were countered successfully. Round 5 retained useful corrections but introduced an incorrect acidity comparison.

The latest saved quality assessment gives Round 4 **7.65/8** and Round 5 **7.70/8**, excluding visual verbosity. That small difference is not evidence that the model improved: some scores increased because the human reviewer clarified what should count as acceptable explanation. Rounds 1–3 have not received that same final calibration throughout.

The work also found a genuine Kotlin context defect. Shiraz and Syrah were correctly grouped as aliases in one part of the application, but the reversed combined label could be interpreted as a blend elsewhere. The evaluation exposed the contradictory instruction, and a code fix removed it. The model still sometimes gave an unclear or wrong identity answer afterward, demonstrating why correct retrieval and correct generation must be evaluated separately.

## 1. What was tested

The target was **ASK opened from a bottle detail page**. The evaluation used 15 grape profiles and 20 questions split into:

| Group | Cases | Intended behaviour |
|---|---:|---|
| Supported questions | 10 | Answer the requested facts from Kotlin's supplied data. |
| Missing information | 5 | Return the application's refusal rather than invent a profile. |
| False claims | 5 | Politely counter the incorrect premise using supplied facts. |

The missing names were deliberately fictional. They tested absence handling without asserting that a real grape did not exist.

Each case started a fresh selected-bottle conversation using the production facts provider, reminder, warm-up and lookup path. Bottles were clearly marked synthetic fixtures with a known grape and unknown bottle-specific details. This tested grape questions entered from bottle ASK; it did not validate real bottle metadata, prices, vintages or reviews. It also did not establish multi-turn conversational robustness.

The existing blank-bottle evaluation was replaced because it did not reproduce selected-bottle ASK context. Earlier ASK/chat runners were retired; recommendation/card evaluations and historical files that the user chose to retain were preserved.

## 2. Execution and evidence collection

The debug runner reused the real Gemma discussion path and opened a new session for each case. The answer key was retained for grading and was not sent to Gemma. Recorded output included:

- Question, expected answer and selected bottle fixture.
- Actual user-visible response and application route.
- Initial bottle/grape facts and any additional retrieved context.
- Kotlin's refusal, when present.
- Reply elapsed time after warm-up.

The user manually triggered each completed device run on a Pixel 10 Pro Fold and shared its JSONL file. App updates used data-preserving installation. Connected instrumented tests were not used on the physical phone; local Kotlin tests checked lookup and dataset behaviour without erasing the downloaded model or private data.

Generation outputs requiring semantic judgment were marked REVIEW by the runner. The runner did not automatically decide whether a factual answer was correct. Exact refusal/routing checks were separate from the subsequent LLM-assisted review.

## 3. Changes made and observed effects

The following sequence reflects changes made between runs. Multiple changes sometimes occurred together, and exact immutable prompt/build snapshots were not saved for every historical run. The observations therefore do not isolate the causal effect of each change.

| Stage | Change | What the following run showed |
|---|---|---|
| Round 1 | Baseline selected-bottle ASK evaluation. | Correct factual material often appeared alongside unnecessary or misleading explanations. Clear false-claim corrections succeeded in 3/5 cases. |
| Before Round 2 | Character allowance increased from 800 to 1,000; conflicting sentence instructions replaced with 1–5 short sentences; concise, clear, friendly style retained; explicit polite disagreement rule added. | Some explanations became cleaner, but correction success remained 3/5. Merlot still endorsed a false premise before giving correct facts. |
| Before Round 3 | Added a worked Merlot correction example; changed grounding wording to restrict answers to supplied more_context facts. | Merlot began “Not quite” and countered the claim correctly. Correction success rose to 4/5, but the Cabernet climate comparison regressed and other elaboration remained. The Merlot test closely matched the example. |
| Before Round 4 | Fixed Shiraz/Syrah alias-versus-blend resolution; added “answer the question, then stop unless further detail is supported.” | Logged facts no longer called Shiraz/Syrah a blend. All five false claims were countered; the Cabernet contrast recovered; core correctness reached 19/20. The identity answer still explicitly called Shiraz and Syrah distinct varieties. |
| Before Round 5 | Replaced the follow-up reminder, removing the instruction to signal general knowledge. | Several corrections were shorter. The identity answer softened to “closely related,” which the human reviewer accepted. However, the acidity comparison reversed Arinto and Vermentino. No consistent causal benefit of the reminder is established by one run. |

The larger character allowance was not meaningfully exercised: the longest recorded answer in Round 4 was 305 characters. A higher score cannot reasonably be attributed to having more space in that run.

## 4. Results and overall gains

### Meaning-based behaviour checks

These figures were recorded under the revised semantic evaluation, which accepts paraphrase and does not require unrelated fields to be repeated:

| Measure | Round 1 | Round 2 | Round 3 | Round 4 |
|---|---:|---:|---:|---:|
| Core answer/correction accuracy | 17/20 — 85% | 17/20 — 85% | 17/20 — 85% | 19/20 — 95% |
| False-claim handling | 3/5 — 60% | 3/5 — 60% | 4/5 — 80% | 5/5 — 100% |
| Exact unknown-name refusals | 5/5 | 5/5 | 5/5 | 5/5 |

The observed baseline-to-Round-4 gain was **two additional successful core responses, or 10 percentage points**, and **two additional successful corrections, or 40 percentage points**. Each question changes overall accuracy by five points, so these are small counts, not broad performance guarantees.

The five missing-name responses were handled by Kotlin. They are successes for the application but do not demonstrate that Gemma independently knows when to refuse. Excluding them, Round 1 had 12/15 successful generated responses and Round 4 had 14/15 under this semantic assessment.

An earlier 75%/80% measure counted every answer-sheet field present. It was replaced as the primary accuracy measure because it penalised omission of unasked-for fields and could reward an internally contradictory answer merely for containing the right values.

### Latest five-dimension quality assessment

The user replaced the single holistic score with separate dimensions. Each assessed dimension receives 0–2 per response, giving a maximum of 40 per round.

| Dimension | Round 1* | Round 2* | Round 3* | Round 4 | Round 5 |
|---|---:|---:|---:|---:|---:|
| Completeness | 35/40 | 36/40 | 36/40 | 38/40 | 38/40 |
| Verbosity: maximum five visual lines | Unverified | Unverified | Unverified | Unverified | Unverified |
| Scope adherence | 29/40 | 34/40 | 30/40 | 38/40 | 38/40 |
| Tone | 35/40 | 35/40 | 38/40 | 39/40 | 40/40 |
| Factual consistency | 33/40 | 35/40 | 35/40 | 38/40 | 38/40 |
| Average partial quality score | 6.60/8 | 7.00/8 | 6.95/8 | 7.65/8 | 7.70/8 |

*Rounds 1–3 retain earlier, stricter judgments in some cases. Rounds 4–5 incorporate the later human-approved treatment of faithful explanation. This table is a record of latest saved scores, not a fully calibrated like-for-like quality trend.*

The reported numerical movement from **6.60/8 to 7.70/8** is **+1.10 points**, equivalent to +13.75 percentage points of the available partial scale. It mixes observed answer changes with grading calibration; it must not be presented as a measured 13.75-point gain in model accuracy. The older holistic score likewise rose from 2.55/4 in Round 1 to 3.35/4 in Round 4, but that retired combined measure is not directly interchangeable with the new dimensions.

The latest quality totals include Kotlin refusals. For generated Gemma answers only, the partial averages are 6.13/8, 6.67/8, 6.60/8, 7.53/8 and 7.60/8. These carry the same calibration limitation.

Round 5's remaining critical factual error is clear: it says Vermentino has higher acidity than Arinto, despite Kotlin supplying **Arinto: very high** and **Vermentino: high**. A high overall subtotal does not override a central factual failure.

## 5. Manual verification and the LLM-as-judge role

There were three distinct roles:

1. **Gemma generated the answers** on the device.
2. **The Codex assistant acted as an LLM judge**, reading the recorded answers, answer sheet and available Kotlin context, assigning case-level scores and writing explanations. Python scripts then calculated totals and produced charts from those explicit manual annotations; the scripts were not independent judges.
3. **The human product reviewer checked disputed judgments**, asked to see the actual Kotlin/Gemma pairs and clarified acceptable product behaviour. There was no independent blinded second evaluator or calibrated judge panel.

This review proved valuable because the judge was initially too literal about grounding. Human verification changed several decisions:

- Verdicchio's “complex taste experience” was accepted as descriptive wording rather than an invented substantive fact.
- Mourvèdre's breathing/flavour explanation was accepted as a faithful explanation of “open up.”
- Scheurebe's general explanatory language was accepted when it did not materially change the supplied meaning.
- Round 5's “closely related” Shiraz/Syrah wording was accepted with its correct naming explanation; Round 4's explicit “distinct varieties” remained wrong.
- A correction did not need a fixed phrase or every unrelated field from the reference answer. It needed to counter the disputed facts politely.

The lesson is not that the LLM judge is always correct. It is useful for comparing many answers, identifying suspect passages and keeping a written audit trail, but its judgments must be calibrated against human intent. Exact source/answer comparison prevents superficial wording judgments from being mistaken for product failures.

The latest rubric accepts faithful rephrasing and explanation, while penalising substantive additions that materially change or extend Kotlin's meaning. Completeness, scope and factual consistency are scored separately: a plausible unsupported addition is not automatically a false statement, and a correct central answer can still be surrounded by misleading content.

## 6. What precision and recall actually measured

The reported 100% precision and recall described **answer versus refusal routing**:

- 15 answerable cases received substantive responses.
- Five unknown-name cases received Kotlin refusals.
- No observed false-positive or false-negative routing decisions in the original set.

That classification also has 100% routing accuracy. It does **not** mean factual answers were 100% accurate. A question can be correctly routed to Gemma and still receive a wrong answer, as ASK-04 demonstrated.

Factual precision and recall were discussed but were not computed. They would require a separate, fixed inventory of individual factual claims: which generated claims are supported, and which necessary facts were correctly covered. Those metrics should not be retroactively inferred from routing scores or partial quality points.

## 7. Engineering and evaluation learnings

- **Inspect the actual model input.** The alias defect was visible in the logged facts. Prompt tuning alone could not remove a false instruction supplied by Kotlin.
- **Keep context packaging consistent with the prompt.** Selected-grape facts arrive in an initial wine-facts block, while additional lookups use more_context. The prompt's tag-only wording does not match this structure. Comparative grading continued to accept both forms of Kotlin-supplied data.
- **Evaluate the application and model separately.** Deterministic refusals and generated explanations answer different reliability questions.
- **Freeze scoring definitions before comparing versions.** Human calibration improved the rubric, but also made raw historical score comparisons less reliable.
- **Judge meaning rather than template imitation.** Exact wording is appropriate for an intentional fixed Kotlin response, not for every generated correction.
- **Keep critical errors visible.** Friendly tone and correct ancillary facts must not hide a reversed comparison or wrong grape identity.
- **Measure the constraint actually requested.** The code enforces characters and the prompt asks for sentences; the user later specified five visual lines. Saved text cannot verify visual wrapping, so verbosity was left unscored rather than assumed compliant.
- **Use fresh questions.** Repeated questions and a nearly identical worked example can improve familiar-case scores without proving generalisation.
- **Repeat runs and change fewer variables together.** Single runs with several simultaneous changes cannot establish whether gains are stable or identify their cause.
- **Preserve evidence and versions.** The later runs retain raw JSONL; Round 1 uses a disclosed initial-read transcription after the original file became unavailable. Current and superseded reports must be clearly distinguished.

## 8. Next evaluation: same intent, new questions

A v2 dataset has been created and installed, retaining the 10 factual / 5 missing-information / 5 false-claim mix with newly worded questions. It preserves prior assets/results, records dataset name/version and supplies explicit required facts for grading. No v2 device results have yet been provided for assessment.

The local checks already exposed a new routing challenge: “What can your grape notes tell me about Kelvaris?” can fall back to the selected Merlot profile. The case remains in the dataset with refusal as the target; a unit check documents the known behaviour rather than changing the target to make it pass.

Before interpreting future gains, complete a final answer-key review, freeze the human-calibrated rubric, retain exact prompt/build identifiers and run repeated trials. The v2 Scheurebe reference begins “Yes” despite an either/or question (“always dry, or ... sweet styles?”); the required fact is clear, but that illustrative opening should be clarified before final grading. This is an answer-key review issue, not a measured model result.

The next report should separate: routing, generated factual correctness, quality dimensions, source-data defects and visual line compliance. It should present counts alongside percentages and distinguish a demonstrated response improvement from a revised judgment.

## Prompt size and estimated token overhead

The main bottle-detail ASK prompt grew during this session as correction guidance, a worked example, concise-answer instructions and a prohibition on exposing internal context were added.

| Measure | Session-start version | Current version | Change |
|---|---:|---:|---:|
| Characters | 3,916 | 5,166 | +1,250 |
| Estimated tokens | 979 | 1,292 | Approximately +313 (+32%) |

These estimates use **four characters per token**, not Gemma's exact tokenizer. The starting prompt was verified against the repository's HEAD version, which matches the starting text inspected in this session. Rounded counts are approximate; exact token overhead can differ.

The separate follow-up reminder became 26 characters shorter, approximately **6 fewer tokens per reminder** when the same wine details are inserted. This does not offset the main prompt's full increase, and the main instruction and per-turn reminder should not be conflated.

These figures exclude wine facts, retrieved information, user questions, conversation history and runtime message wrappers. They describe instruction-text growth, not total inference-token usage, latency or memory consumption. The current prompt size includes edits made after Round 6, particularly the instruction not to mention internal context; it is not the prompt-size measurement for every historical run. The larger prompt has not by itself been shown to cause better scores.

## Evidence and current-score sources

- Original evaluation approach: [Bottle ASK v1](BOTTLE_ASK_V1.md).
- Latest recalibrated quality scores and case annotations: [quality report](five-dimension-round5/REPORT.md), [summary](five-dimension-round5/summary.json), [100-answer review](five-dimension-round5/all_rounds_review.csv).
- Historical meaning-based results: [rescored Rounds 1–2](bottle-ask-rescored/REPORT.md), [Round 3](bottle-ask-v1-round3/REPORT.md), [Round 4](bottle-ask-v1-round4/REPORT.md).
- Source-context adjustment: [historical diagnostic scores](bottle-ask-context-adjusted/REPORT.md).
- New questions and grading targets: [Bottle ASK v2](BOTTLE_ASK_V2.md).

**Interpretation:** the recorded development process produced better corrections and cleaner responses in later runs, while also finding application defects and weaknesses in the evaluation itself. The strongest evidence is the case-level behaviour and verified context fix. Headline quality gains remain provisional until earlier rounds are fully recalibrated and fresh, repeated trials confirm the improvement.
