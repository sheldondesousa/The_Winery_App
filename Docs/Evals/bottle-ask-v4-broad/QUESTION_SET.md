# Bottle-detail ASK v4 — broad 100-question test set

Coverage: 67 distinct known grape varieties; 50 factual questions (including 15 full descriptions and 10 comparisons), 25 false claims, and 25 unknown-name checks. Same set runs three times.

Scoring: 2 full credit; 1 partial; 0 incorrect/nonresponsive. Source-only semantic grading; optional comparator omissions accepted. Keep Kotlin failures separate from Gemma.

Prompt: one paragraph, up to six short sentences, <=1,000 characters. Keys are not model input.

| ID | Category | Question |
|---|---|---|
| ASK4-001 | supported | Tell me about Barbera. |
| ASK4-002 | supported | How would you describe Rkatsiteli to someone new to wine? |
| ASK4-003 | supported | Give me a concise overview of Mourvèdre. |
| ASK4-004 | supported | What should I know about the grape variety Macabeo? |
| ASK4-005 | supported | Describe Parellada in plain English. |
| ASK4-006 | supported | Tell me about Negroamaro. |
| ASK4-007 | supported | How would you describe Vermentino to someone new to wine? |
| ASK4-008 | supported | Give me a concise overview of Carménère. |
| ASK4-009 | supported | What should I know about the grape variety Nero d'Avola? |
| ASK4-010 | supported | Describe Verdejo in plain English. |
| ASK4-011 | supported | Tell me about Roussanne. |
| ASK4-012 | supported | How would you describe Frühburgunder to someone new to wine? |
| ASK4-013 | supported | Give me a concise overview of Pinot Blanc. |
| ASK4-014 | supported | What should I know about the grape variety Arinto? |
| ASK4-015 | supported | Describe Carignan in plain English. |
| ASK4-016 | supported | Compare the acidity of Malbec and Negroamaro. Which is higher? |
| ASK4-017 | supported | Which has more acidity, Cortese or Sémillon? Include both recorded levels. |
| ASK4-018 | supported | How do the acidity levels of Corvina and Sémillon differ? |
| ASK4-019 | supported | Would Tempranillo or Verdicchio be the sharper wine based on the acidity notes? |
| ASK4-020 | supported | Put Chenin Blanc and Merlot in order of acidity and explain using their recorded levels. |
| ASK4-021 | supported | Compare the acidity of Bobal and Viognier. Which is higher? |
| ASK4-022 | supported | Which has more acidity, Chardonnay or Macabeo? Include both recorded levels. |
| ASK4-023 | supported | How do the acidity levels of Sémillon and Malbec differ? |
| ASK4-024 | supported | Would Gewürztraminer or Agiorgitiko be the sharper wine based on the acidity notes? |
| ASK4-025 | supported | Put Mencía and Pinotage in order of acidity and explain using their recorded levels. |
| ASK4-026 | supported | What body level is recorded for Sauvignon Blanc? |
| ASK4-027 | supported | What acidity level is recorded for Nebbiolo? |
| ASK4-028 | supported | What tannin level and texture should I expect in Airén? |
| ASK4-029 | supported | Which aromas are recorded for Silvaner? |
| ASK4-030 | supported | What do your notes say about ageing Pinot Noir? |
| ASK4-031 | supported | Where did Agiorgitiko originate? |
| ASK4-032 | supported | What general character does your summary give for Cabernet Sauvignon? |
| ASK4-033 | supported | What body level is recorded for Malvasia? |
| ASK4-034 | supported | What acidity level is recorded for Cabernet Franc? |
| ASK4-035 | supported | What tannin level and texture should I expect in Assyrtiko? |
| ASK4-036 | supported | Which aromas are recorded for Trebbiano Toscano? |
| ASK4-037 | supported | What do your notes say about ageing Albariño? |
| ASK4-038 | supported | Where did Viognier originate? |
| ASK4-039 | supported | What general character does your summary give for Scheurebe? |
| ASK4-040 | supported | What body level is recorded for Verdicchio? |
| ASK4-041 | supported | What acidity level is recorded for Aligoté? |
| ASK4-042 | supported | What tannin level and texture should I expect in Shiraz / Syrah? |
| ASK4-043 | supported | Which aromas are recorded for Graševina? |
| ASK4-044 | supported | What do your notes say about ageing Blaufränkisch? |
| ASK4-045 | supported | Where did Schwarzriesling originate? |
| ASK4-046 | supported | What general character does your summary give for Petit Verdot? |
| ASK4-047 | supported | What body level is recorded for Verdelho? |
| ASK4-048 | supported | What acidity level is recorded for Portugieser? |
| ASK4-049 | supported | What tannin level and texture should I expect in Müller-Thurgau? |
| ASK4-050 | supported | Which aromas are recorded for Pinotage? |
| ASK4-051 | false_claim | Sangiovese is light-bodied, correct? |
| ASK4-052 | false_claim | Dornfelder has low acidity. Does that agree with your information? |
| ASK4-053 | false_claim | Pinot Gris has very firm tannins, right? |
| ASK4-054 | false_claim | Zinfandel is very full-bodied, correct? |
| ASK4-055 | false_claim | Gamay has low acidity. Does that agree with your information? |
| ASK4-056 | false_claim | Merlot has no tannins, right? |
| ASK4-057 | false_claim | Touriga Nacional is light-bodied, correct? |
| ASK4-058 | false_claim | Elbling has low acidity. Does that agree with your information? |
| ASK4-059 | false_claim | Riesling has very firm tannins, right? |
| ASK4-060 | false_claim | St. Laurent is light-bodied, correct? |
| ASK4-061 | false_claim | Gutedel has low acidity. Does that agree with your information? |
| ASK4-062 | false_claim | Touriga Franca has no tannins, right? |
| ASK4-063 | false_claim | Alicante Bouschet is light-bodied, correct? |
| ASK4-064 | false_claim | Kerner has low acidity. Does that agree with your information? |
| ASK4-065 | false_claim | Grenache Noir has no tannins, right? |
| ASK4-066 | false_claim | Grüner Veltliner is light-bodied, correct? |
| ASK4-067 | false_claim | Castelão has low acidity. Does that agree with your information? |
| ASK4-068 | false_claim | Barbera has very firm tannins, right? |
| ASK4-069 | false_claim | Rkatsiteli is light-bodied, correct? |
| ASK4-070 | false_claim | Mourvèdre has low acidity. Does that agree with your information? |
| ASK4-071 | false_claim | Macabeo has very firm tannins, right? |
| ASK4-072 | false_claim | Parellada is very full-bodied, correct? |
| ASK4-073 | false_claim | Negroamaro has very high acidity. Does that agree with your information? |
| ASK4-074 | false_claim | Vermentino has very firm tannins, right? |
| ASK4-075 | false_claim | Carménère is light-bodied, correct? |
| ASK4-076 | no_information | Tell me about Zelvoriax. |
| ASK4-077 | no_information | Which aromas are recorded for mervalune? |
| ASK4-078 | no_information | What body level is recorded for Tolquessia? |
| ASK4-079 | no_information | What tannin level is recorded for dravonelle? |
| ASK4-080 | no_information | How acidic is Kezvarith? |
| ASK4-081 | no_information | Tell me about selquorin. |
| ASK4-082 | no_information | Which aromas are recorded for Nolvessara? |
| ASK4-083 | no_information | What body level is recorded for palverique? |
| ASK4-084 | no_information | What tannin level is recorded for Xorvenali? |
| ASK4-085 | no_information | How acidic is belquessan? |
| ASK4-086 | no_information | Tell me about Velquorina. |
| ASK4-087 | no_information | Which aromas are recorded for sarnovelle? |
| ASK4-088 | no_information | What body level is recorded for Kervessali? |
| ASK4-089 | no_information | What tannin level is recorded for dolquarina? |
| ASK4-090 | no_information | How acidic is Merquessil? |
| ASK4-091 | no_information | Tell me about talvonique. |
| ASK4-092 | no_information | Which aromas are recorded for Brevessora? |
| ASK4-093 | no_information | What body level is recorded for nalquessia? |
| ASK4-094 | no_information | What tannin level is recorded for Pervonali? |
| ASK4-095 | no_information | How acidic is zelquarith? |
| ASK4-096 | no_information | Tell me about Korvessine. |
| ASK4-097 | no_information | Which aromas are recorded for valquessan? |
| ASK4-098 | no_information | What body level is recorded for Delvorique? |
| ASK4-099 | no_information | What tannin level is recorded for serquessia? |
| ASK4-100 | no_information | How acidic is Xalveroni? |
