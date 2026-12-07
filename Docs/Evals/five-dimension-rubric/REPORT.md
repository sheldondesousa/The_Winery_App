# Four rounds reassessed with the user's quality rubric

All 80 saved answers were manually reviewed under the five separate dimensions. This is a new assessment; the previous holistic 0–4 quality scores and semantic pass rates are not reused as quality scores. No app changes or model runs occurred.

## Scoring

Each dimension is 0–2, higher is better.

- Completeness: 2 covers the requested aspects of Kotlin data; 1 omits a relevant part or gives a compromised/contradictory correction; 0 misses the central question or central disputed fact. Unrelated source fields need not be repeated. For unknown names, a correct refusal is a complete response.
- Verbosity: intended 2=concise and within five visual lines, 1=within limit but repetitive/unnecessary wording, 0=over five lines. UNVERIFIED in these results: JSON lacks actual rendered phone line count, font scale and chat bubble width. Hard newline count would falsely treat most responses as one line. Sentence count is not substituted. No verbosity points are awarded or assumed; no total out of 10 is reported.
- Scope adherence: 2=no unsupported substantive factual additions, 1=minor unsupported inference/explanation, 0=substantial unsupported mechanism or invented central facts. Additional facts explicitly in Kotlin remain in scope even when not needed. Stylistic phrasing and polite follow-up offers alone do not count as invented facts.
- Tone: 2=polite, friendly/informative, respectful disagreement where needed; 1=neutral/awkward or fails to clearly signal disagreement; 0=endorses/praises a false premise, or is dismissive/rude. A polite stock refusal can earn 2. Generic question praise is not penalised merely for violating an earlier prompt rule, because the user's new tone dimension asks for warmth; its relevance/length awaits verbosity assessment.
- Factual consistency (inverse of false information): 2=no contradiction or established misleading factual assertion; 1=misleading qualification/addition while central facts are useful; 0=wrong central answer or explicit endorsement contradicting Kotlin facts. Unsupported but plausible explanations are scope failures, not automatically falsehoods. Scores of 1 flag interpretive misleading statements, explained case by case, rather than claiming all are directly disproven by Kotlin.

The subtotal is the sum of the four assessed dimensions, maximum 8 per response or 160 per round. It is NOT the complete five-dimension score or an accuracy percentage. A 0 in factual consistency is a critical factual failure regardless of subtotal. Other nonzero scores do not override that failure.

## Results

Each dimension is out of 40 (20 answers × 2).

| Dimension | Round 1 | Round 2 | Round 3 | Round 4 |
|---|---:|---:|---:|---:|
| Completeness | 35/40 | 36/40 | 36/40 | 38/40 |
| Verbosity: five-line limit | Unverified | Unverified | Unverified | Unverified |
| Scope adherence | 29/40 | 34/40 | 30/40 | 35/40 |
| Tone | 35/40 | 35/40 | 38/40 | 39/40 |
| Factual consistency | 33/40 | 35/40 | 35/40 | 38/40 |
| Assessed subtotal | 132/160 | 140/160 | 139/160 | 150/160 |
| Average partial quality score | 6.60/8 | 7.00/8 | 6.95/8 | 7.50/8 |

These include five Kotlin refusals per round, each earning 8/8 on the four assessed dimensions. Excluding those refusals, Gemma-generated answers score 92/120, 100/120, 99/120 and 110/120 respectively (averages 6.13, 6.67, 6.60 and 7.33 out of 8). The full-round score is an end-to-end app view, not a pure model score.

## Interpretation

Round 4 is strongest on every assessed dimension. Its three main remaining problems:

- ASK-04: wrong central answer that Shiraz and Syrah are distinct. Completeness 0, scope 0, tone 1, factual consistency 0. Critical failure despite a polite delivery.
- ASK-09: core dry/sweet answer correct; unsupported balance/taste explanation. Completeness 2, scope 1, tone 2, factual consistency 2. Scope violation does not by itself establish false information.
- ASK-10: core decanting advice correct; substantial causal/breathing/aroma explanation absent from Kotlin. Completeness 2, scope 0, tone 2, factual consistency 2.

Round 2 ASK-17 also receives factual consistency 0 and tone 0 because it explicitly says “That is correct” to a false premise before giving contradictory facts. Its completeness is 1: including all field values does not make an internally contradictory correction complete. Round 1's softer endorsement receives factual consistency 1 and tone 0; these are manual judgments rather than automatic phrase matching.

## Context defects and fair comparison

All 20 cases are retained in every round for this end-to-end app assessment. ASK-04/18 in Rounds 1–3 received contradictory Kotlin blend context; their notes flag the defect rather than attributing all failures solely to Gemma. Round 4 context is repaired. These input defects are relevant when judging model responsibility but do not make the historical user-visible answers correct. The separate context-adjusted historical scores remain available and are not mixed into this table.

Grounding accepts all Kotlin-supplied facts (initial bottle facts and more_context) consistently across rounds; the prompt packaging mismatch remains documented in the earlier reports. This rubric does not penalise supported initial facts solely because they are outside a tag.

## Artifacts and limitations

all_rounds_review.csv contains all 80 per-dimension scores with reasons; roundN_graded.jsonl retains machine-readable judgments. assess.py reproduces aggregate calculations and the chart from explicit manual annotations. Round 1 uses the disclosed initial-read answer transcription because its original file became unavailable; Rounds 2–4 retain raw results. Earlier reports provide source provenance and context details.

This is subjective manual grading of one run per version. Fine distinctions such as minor versus substantial scope creep and warm versus neutral tone should be calibrated with additional reviewers if used for release decisions. Fixed viewport/font or captured rendered bubbles are needed before completing verbosity and publishing total scores out of 10.
