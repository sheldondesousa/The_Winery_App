# Rubric-derived claim metrics — 100-question evaluation

These measurements assess content, not the decision to answer or decline. They complement the quality rubric and do not replace tone or visual verbosity scoring.

| Measure | Result | Calculation |
|---|---:|---|
| Completeness recall | **96.0%** | 95 required facts correctly covered / 99 required facts |
| Combined scope and factual precision, whole app | **93.4%** | 323 supported, relevant factual claims / 346 factual claims made |
| Content F1 | **94.6%** | Harmonic mean of the preceding micro precision and recall |
| Gemma-only combined precision | **96.1%** | 323 supported, relevant claims / 336 generated factual claims |

The main precision includes the unrelated Kotlin winery list. Gemma-only precision excludes its ten annotated claims. These two denominators answer different questions: reliability of all displayed factual content versus reliability of model-generated factual content. Content F1 is reported for the whole app; no Gemma-only F1 is inferred by mixing subsets.

## Annotation method

The Codex assistant, acting as an LLM judge, manually decomposed each displayed answer into factual assertions and each answerable question into minimal relevant reference facts. Python only aggregated the annotations. There has not yet been independent human validation of every atomic claim or its segmentation.

- Repeated claims within one response count once. The same fact in different responses counts each time because it is a separate occurrence.
- Each aroma and each body/acidity/tannin value is a separate fact. A paired climate contrast or origin statement is treated as a relational fact. Recorded tannin entries include a softer-than comparison where that comparison is part of the field; unrelated body/acidity fields are not required for a tannin question.
- Natural paraphrases and faithful sensory explanations are accepted, consistently with the human-calibrated scope interpretation. Correct comparative levels can cover the higher/lower conclusion by direct inference.
- Unsupported names, contradictory identity claims and unsupported assertions of source unavailability fail precision. Correct values still receive recall credit even where another sentence is misleading; precision captures the additional error.
- Source-supported information about the wrong subject fails combined scope/factual precision. It is classified as irrelevant rather than automatically false. The same applies to the irrelevant Kotlin list.
- Offers, politeness, policy statements and acknowledgments of missing information are not positive wine facts. Thus a correct refusal does not receive artificial factual-precision credit or a zero precision penalty.
- The 25 missing-information questions are excluded from factual recall: they require a decline, not a grape fact. Their appropriate handling remains in the separate response-decision assessment. Unsolicited factual content in such replies still enters the precision denominator and can fail scope.

## Meaning and limits

96.0% recall means most of the minimal requested facts were present; it does not mean that 96% of whole answers were wholly correct. 93.4% combined precision means most claims were both accepted as supported and relevant; it is not the percentage of claims independently verified as scientifically true. Irrelevant claims lower precision even if true.

These are pooled (micro) metrics. More verbose answers contribute more claims, and the repeated-template question families contribute correlated evidence. Different defensible claim segmentation or a narrower definition of allowed explanation can change the counts. The figures are therefore provisional annotations for human audit, not an objective tokenizer-like measurement or a validated benchmark. No confidence interval or statistical significance is claimed from a single run.

Source: preserved raw_results.jsonl. Audit files: generated_claims.csv (346 rows), required_facts.csv (99 rows), claim_metrics_by_case.csv (100 cases), claim_metrics_summary.json and reproducible claim_metrics.py. These are new content metrics; the existing answer/decline decision metrics (100% precision, 98.7% recall, 99% accuracy, 99.3% F1) remain a separate assessment.
