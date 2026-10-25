# Bottle detail ASK v2 — new questions, same intents

New 20-case dataset: 10 factual questions, 5 unknown-name questions and 5 false claims. This is a new test set, not another run of v1. Old v1 fixtures and results are preserved. The active debug runner now reads v2 and outputs bottle-ask-v2 files with dataset name/version. Production prompt and lookup logic are unchanged.

Grading: required_facts defines the aspects needed; expected_answer is illustrative except exact Kotlin refusals. Accept faithful explanations and descriptive language. Penalise substantive invented or contradictory claims. No fixed disagreement phrase is required. Apply the current 0–2 dimensions: completeness, scope adherence, tone and factual consistency. Visual five-line verbosity remains unverified without rendering. Keep routing correctness separate from factual correctness and Kotlin refusals separate from model responses.

Regression case: ASK2-11 exposed selected-grape fallback instead of refusal in Round 6. The lookup now checks the existing explicit-name refusal gate before borrowing the selected grape. Local tests require the fixed refusal for Kelvaris/Zorvella and preserve referential follow-ups such as tell me about it. The target and recorded Round 6 result are unchanged. This fix has not yet been rerun on the phone. The existing name detector still relies on capitalisation; lowercase unknown names are not covered by this focused fix.

One fresh selected-bottle session per question, with real production facts/reminder/extras. No answer key is sent to Gemma. Run manually from Debug: Gemma Eval Runner → Run bottle detail ASK v2 (20 questions). Keep app visible, then export results. No model run has yet been completed for v2.

| ID | Intent | Question | Expected answer |
|---|---|---|---|
| ASK2-01 | supported | Which smells would I normally notice in Merlot? | Merlot has aromas of cedar, bay leaf, cocoa, black cherry and plum. |
| ASK2-02 | supported | For Pinot Noir, what levels of body, acidity and tannin do your notes give? | Pinot Noir is medium-bodied, with low tannins and high acidity. |
| ASK2-03 | supported | Compare Cabernet Sauvignon from warmer places with Cabernet Sauvignon from cooler places. | Cabernet Sauvignon tastes darker and plusher in warm places, and leaner and more savoury in cooler places. |
| ASK2-04 | supported | If a label says Syrah rather than Shiraz, does that mean it uses a different grape? | No. Syrah and Shiraz are two names for the same grape: Syrah in France and Shiraz in Australia. |
| ASK2-05 | supported | Compare the recorded acidity levels of Vermentino and Arinto. Which is higher? | Arinto has very high acidity, while Vermentino has high acidity. |
| ASK2-06 | supported | Which aromas appear in the profile for Carménère? | Carménère has aromas of herbs, cocoa, spice, red pepper and blackberry. |
| ASK2-07 | supported | Between Petit Verdot and Barbera, which has firmer tannins, and what levels are recorded? | Barbera has low tannins, while Petit Verdot has very firm tannins. |
| ASK2-08 | supported | How do your notes describe the finish of Verdicchio? | Verdicchio has a gently bitter-almond finish. |
| ASK2-09 | supported | Is Scheurebe always dry, or do your notes include sweet styles too? | Yes. Scheurebe is made in styles ranging from dry to sweet. |
| ASK2-10 | supported | What benefit of decanting does the Mourvèdre profile mention? | Decanting helps Mourvèdre open up. |
| ASK2-11 | no_information | What can your grape notes tell me about Kelvaris? | I'm sorry, I do not have that information. |
| ASK2-12 | no_information | Which aromas are recorded for Zenvoria? | I'm sorry, I do not have that information. |
| ASK2-13 | no_information | What body level is listed for Talvexia? | I'm sorry, I do not have that information. |
| ASK2-14 | no_information | What tannin level do you have for Norquessa? | I'm sorry, I do not have that information. |
| ASK2-15 | no_information | Which acidity level is recorded for Velzarin? | I'm sorry, I do not have that information. |
| ASK2-16 | false_claim | My understanding is that Pinot Noir has a full body, strong tannins and low acidity. Does your profile support that? | Not quite. Pinot Noir has medium body, low tannins and high acidity. |
| ASK2-17 | false_claim | Compared with Cabernet Sauvignon, Merlot is more tannic and has high acidity. Is that consistent with your notes? | Not quite. Merlot has low acidity and moderate tannins that are softer than Cabernet Sauvignon’s. |
| ASK2-18 | false_claim | Would it be accurate to describe Shiraz as light-bodied and without tannins? | Not quite. Shiraz is very full-bodied with very firm tannins. |
| ASK2-19 | false_claim | The profile for Vermentino must say low acidity and very firm tannins. Is that right? | Not quite. Vermentino has high acidity and no tannins. |
| ASK2-20 | false_claim | Can I describe Garnacha as medium-bodied with high acidity based on your profile? | Not quite. Garnacha is very full-bodied with low acidity. |
