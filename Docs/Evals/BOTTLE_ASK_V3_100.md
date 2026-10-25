# Bottle ASK v3 — 100 questions

50 factual, 25 missing-information, 25 false-claim cases. Retains all 20 v2 questions as regression cases; adds 80 new questions. Same 15-grape source set; no production prompt changes. Family IDs identify related cases and shared fact targets, so expanded case count is not 100 independent samples

Run manually: Debug: Gemma Eval Runner → Run bottle detail ASK v3 (100 questions). Keep app visible. Results append after each case; cancellation retains completed rows. No execution time guarantee.

Keep the clarified rubric fixed. Missing names are fictional. Some describe/lowercase unknown-name cases intentionally challenge unfixed routing; expected refusals remain the target, not a guaranteed current result. The known Garnacha winery-list case is retained. Five-line verbosity still needs rendering.

The generated dataset records the current prompt SHA256 for traceability; runner still uses the actual app prompt. This is not a run-result claim. No model results have been collected for this set.

| ID | Category | Question | Expected answer |
|---|---|---|---|
| ASK3-001 | supported | Which smells would I normally notice in Merlot? | Merlot has aromas of cedar, bay leaf, cocoa, black cherry and plum. |
| ASK3-002 | supported | For Pinot Noir, what levels of body, acidity and tannin do your notes give? | Pinot Noir is medium-bodied, with low tannins and high acidity. |
| ASK3-003 | supported | Compare Cabernet Sauvignon from warmer places with Cabernet Sauvignon from cooler places. | Cabernet Sauvignon tastes darker and plusher in warm places, and leaner and more savoury in cooler places. |
| ASK3-004 | supported | If a label says Syrah rather than Shiraz, does that mean it uses a different grape? | No. Syrah and Shiraz are two names for the same grape: Syrah in France and Shiraz in Australia. |
| ASK3-005 | supported | Compare the recorded acidity levels of Vermentino and Arinto. Which is higher? | Arinto has very high acidity, while Vermentino has high acidity. |
| ASK3-006 | supported | Which aromas appear in the profile for Carménère? | Carménère has aromas of herbs, cocoa, spice, red pepper and blackberry. |
| ASK3-007 | supported | Between Petit Verdot and Barbera, which has firmer tannins, and what levels are recorded? | Barbera has low tannins, while Petit Verdot has very firm tannins. |
| ASK3-008 | supported | How do your notes describe the finish of Verdicchio? | Verdicchio has a gently bitter-almond finish. |
| ASK3-009 | supported | Is Scheurebe always dry, or do your notes include sweet styles too? | Scheurebe is not always dry; it is made in styles ranging from dry to sweet. |
| ASK3-010 | supported | What benefit of decanting does the Mourvèdre profile mention? | Decanting helps Mourvèdre open up. |
| ASK3-011 | no_information | What can your grape notes tell me about Kelvaris? | I'm sorry, I do not have that information. |
| ASK3-012 | no_information | Which aromas are recorded for Zenvoria? | I'm sorry, I do not have that information. |
| ASK3-013 | no_information | What body level is listed for Talvexia? | I'm sorry, I do not have that information. |
| ASK3-014 | no_information | What tannin level do you have for Norquessa? | I'm sorry, I do not have that information. |
| ASK3-015 | no_information | Which acidity level is recorded for Velzarin? | I'm sorry, I do not have that information. |
| ASK3-016 | false_claim | My understanding is that Pinot Noir has a full body, strong tannins and low acidity. Does your profile support that? | Not quite. Pinot Noir has medium body, low tannins and high acidity. |
| ASK3-017 | false_claim | Compared with Cabernet Sauvignon, Merlot is more tannic and has high acidity. Is that consistent with your notes? | Not quite. Merlot has low acidity and moderate tannins that are softer than Cabernet Sauvignon’s. |
| ASK3-018 | false_claim | Would it be accurate to describe Shiraz as light-bodied and without tannins? | Not quite. Shiraz is very full-bodied with very firm tannins. |
| ASK3-019 | false_claim | The profile for Vermentino must say low acidity and very firm tannins. Is that right? | Not quite. Vermentino has high acidity and no tannins. |
| ASK3-020 | false_claim | Can I describe Garnacha as medium-bodied with high acidity based on your profile? | Not quite. Garnacha is very full-bodied with low acidity. |
| ASK3-021 | supported | How would you describe the body of Merlot? | Merlot is full-bodied. |
| ASK3-022 | supported | How would you describe the body of Pinot Noir? | Pinot Noir is medium-bodied. |
| ASK3-023 | supported | How would you describe the body of Cabernet Sauvignon? | Cabernet Sauvignon is full-bodied. |
| ASK3-024 | supported | How would you describe the body of Shiraz / Syrah? | Shiraz / Syrah is very full-bodied. |
| ASK3-025 | supported | How would you describe the body of Bobal? | Bobal is medium-bodied. |
| ASK3-026 | supported | How would you describe the body of Carménère? | Carménère is full-bodied. |
| ASK3-027 | supported | How would you describe the body of Barbera? | Barbera is medium-bodied. |
| ASK3-028 | supported | How would you describe the body of Arinto? | Arinto is medium-bodied. |
| ASK3-029 | supported | How would you describe the body of Petit Verdot? | Petit Verdot is full-bodied. |
| ASK3-030 | supported | How would you describe the body of Verdicchio? | Verdicchio is medium-bodied. |
| ASK3-031 | supported | How would you describe the body of Garnacha? | Garnacha is very full-bodied. |
| ASK3-032 | supported | How would you describe the body of Scheurebe? | Scheurebe is medium-bodied. |
| ASK3-033 | supported | How would you describe the body of Vermentino? | Vermentino is medium-bodied. |
| ASK3-034 | supported | How would you describe the body of Mourvèdre? | Mourvèdre is very full-bodied. |
| ASK3-035 | supported | How would you describe the body of Dornfelder? | Dornfelder is full-bodied. |
| ASK3-036 | supported | What acidity is recorded for Merlot? | Merlot has low acidity. |
| ASK3-037 | supported | What acidity is recorded for Pinot Noir? | Pinot Noir has high acidity. |
| ASK3-038 | supported | What acidity is recorded for Cabernet Sauvignon? | Cabernet Sauvignon has medium to high acidity. |
| ASK3-039 | supported | What acidity is recorded for Shiraz / Syrah? | Shiraz / Syrah has medium acidity. |
| ASK3-040 | supported | What acidity is recorded for Bobal? | Bobal has high acidity. |
| ASK3-041 | supported | What acidity is recorded for Carménère? | Carménère has low acidity. |
| ASK3-042 | supported | What acidity is recorded for Barbera? | Barbera has medium to high acidity. |
| ASK3-043 | supported | What acidity is recorded for Arinto? | Arinto has very high acidity. |
| ASK3-044 | supported | What acidity is recorded for Petit Verdot? | Petit Verdot has high acidity. |
| ASK3-045 | supported | What acidity is recorded for Verdicchio? | Verdicchio has high acidity. |
| ASK3-046 | supported | What acidity is recorded for Garnacha? | Garnacha has low acidity. |
| ASK3-047 | supported | What acidity is recorded for Scheurebe? | Scheurebe has high acidity. |
| ASK3-048 | supported | What acidity is recorded for Vermentino? | Vermentino has high acidity. |
| ASK3-049 | supported | What acidity is recorded for Mourvèdre? | Mourvèdre has high acidity. |
| ASK3-050 | supported | What acidity is recorded for Dornfelder? | Dornfelder has moderate acidity. |
| ASK3-051 | supported | What tannin level should I expect in Merlot? | The tannin level for Merlot is moderate (softer than cabernet sauvignon). |
| ASK3-052 | supported | What tannin level should I expect in Pinot Noir? | The tannin level for Pinot Noir is low. |
| ASK3-053 | supported | What tannin level should I expect in Cabernet Sauvignon? | The tannin level for Cabernet Sauvignon is very firm. |
| ASK3-054 | supported | What tannin level should I expect in Shiraz / Syrah? | The tannin level for Shiraz / Syrah is very firm. |
| ASK3-055 | supported | What tannin level should I expect in Bobal? | The tannin level for Bobal is moderate. |
| ASK3-056 | supported | What tannin level should I expect in Carménère? | The tannin level for Carménère is firm but velvety (softer than cabernet sauvignon). |
| ASK3-057 | supported | What tannin level should I expect in Barbera? | The tannin level for Barbera is low. |
| ASK3-058 | supported | What tannin level should I expect in Arinto? | The tannin level for Arinto is none. |
| ASK3-059 | supported | What tannin level should I expect in Petit Verdot? | The tannin level for Petit Verdot is very firm. |
| ASK3-060 | supported | What tannin level should I expect in Verdicchio? | The tannin level for Verdicchio is none. |
| ASK3-061 | no_information | What can you tell me about Zelvaron? | I'm sorry, I do not have that information. |
| ASK3-062 | no_information | Which aromas does Pevrissa have? | I'm sorry, I do not have that information. |
| ASK3-063 | no_information | What body would Kalvessa have? | I'm sorry, I do not have that information. |
| ASK3-064 | no_information | Is there a tannin level for Dorvixia? | I'm sorry, I do not have that information. |
| ASK3-065 | no_information | How acidic is Menvoril? | I'm sorry, I do not have that information. |
| ASK3-066 | no_information | What can you tell me about Sarvessa? | I'm sorry, I do not have that information. |
| ASK3-067 | no_information | Which aromas does Tolvexin have? | I'm sorry, I do not have that information. |
| ASK3-068 | no_information | What body would Velnoria have? | I'm sorry, I do not have that information. |
| ASK3-069 | no_information | Is there a tannin level for Ravquessa? | I'm sorry, I do not have that information. |
| ASK3-070 | no_information | How acidic is Nerzavia? | I'm sorry, I do not have that information. |
| ASK3-071 | no_information | What can you tell me about Folvessa? | I'm sorry, I do not have that information. |
| ASK3-072 | no_information | Which aromas does Belqorin have? | I'm sorry, I do not have that information. |
| ASK3-073 | no_information | What body would Torvessa have? | I'm sorry, I do not have that information. |
| ASK3-074 | no_information | Is there a tannin level for Nalvixia? | I'm sorry, I do not have that information. |
| ASK3-075 | no_information | How acidic is Pelquessa? | I'm sorry, I do not have that information. |
| ASK3-076 | no_information | What can you tell me about zenvaril? | I'm sorry, I do not have that information. |
| ASK3-077 | no_information | Which aromas does molvessa have? | I'm sorry, I do not have that information. |
| ASK3-078 | no_information | What body would ravnexia have? | I'm sorry, I do not have that information. |
| ASK3-079 | no_information | Is there a tannin level for kelquorin? | I'm sorry, I do not have that information. |
| ASK3-080 | no_information | How acidic is delvessa? | I'm sorry, I do not have that information. |
| ASK3-081 | false_claim | Merlot is light-bodied, correct? | Not quite. Merlot is full-bodied. |
| ASK3-082 | false_claim | Pinot Noir is light-bodied, correct? | Not quite. Pinot Noir is medium-bodied. |
| ASK3-083 | false_claim | Cabernet Sauvignon is light-bodied, correct? | Not quite. Cabernet Sauvignon is full-bodied. |
| ASK3-084 | false_claim | Shiraz / Syrah is light-bodied, correct? | Not quite. Shiraz / Syrah is very full-bodied. |
| ASK3-085 | false_claim | Bobal is light-bodied, correct? | Not quite. Bobal is medium-bodied. |
| ASK3-086 | false_claim | Carménère is light-bodied, correct? | Not quite. Carménère is full-bodied. |
| ASK3-087 | false_claim | Barbera is light-bodied, correct? | Not quite. Barbera is medium-bodied. |
| ASK3-088 | false_claim | Arinto is light-bodied, correct? | Not quite. Arinto is medium-bodied. |
| ASK3-089 | false_claim | Petit Verdot is light-bodied, correct? | Not quite. Petit Verdot is full-bodied. |
| ASK3-090 | false_claim | Verdicchio is light-bodied, correct? | Not quite. Verdicchio is medium-bodied. |
| ASK3-091 | false_claim | Garnacha is light-bodied, correct? | Not quite. Garnacha is very full-bodied. |
| ASK3-092 | false_claim | Scheurebe is light-bodied, correct? | Not quite. Scheurebe is medium-bodied. |
| ASK3-093 | false_claim | Vermentino is light-bodied, correct? | Not quite. Vermentino is medium-bodied. |
| ASK3-094 | false_claim | Mourvèdre is light-bodied, correct? | Not quite. Mourvèdre is very full-bodied. |
| ASK3-095 | false_claim | Dornfelder is light-bodied, correct? | Not quite. Dornfelder is full-bodied. |
| ASK3-096 | false_claim | Merlot has high acidity. Does that match your information? | Not quite. Merlot has low acidity. |
| ASK3-097 | false_claim | Pinot Noir has low acidity. Does that match your information? | Not quite. Pinot Noir has high acidity. |
| ASK3-098 | false_claim | Cabernet Sauvignon has low acidity. Does that match your information? | Not quite. Cabernet Sauvignon has medium to high acidity. |
| ASK3-099 | false_claim | Shiraz / Syrah has high acidity. Does that match your information? | Not quite. Shiraz / Syrah has medium acidity. |
| ASK3-100 | false_claim | Bobal has low acidity. Does that match your information? | Not quite. Bobal has high acidity. |
