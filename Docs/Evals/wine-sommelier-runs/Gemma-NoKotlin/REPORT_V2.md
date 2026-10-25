# Uncork card evals v2: Gemma without Kotlin interference (Run 4 = OLD flow, used only to test the scorer)

Calls: 167 (Eval A 67, Eval B 100). Every failure below is Gemma's. PASS/FAIL come from DB lookups; UNVERIFIED = needs adjudication (queue file).

## Eval A: card list (Call 1)

### Does Gemma follow the output format?

- Reply is strictly valid JSON: **53 of 67** (79%)
- Exactly three wines (as asked): 35 of 67
- Every wine has all four keys: 150 of 154; extra keys written: 21
- Missing info written as: name: null 0, 'Unknown'-style string 0, key missing 4; country: null 0, 'Unknown'-style string 0, key missing 0; province: null 0, 'Unknown'-style string 28, key missing 0; variety: null 0, 'Unknown'-style string 11, key missing 2  (prompt asks for null)
- Cards actually shown to the user: 103; responses showing no cards: 22 of 67

### Does each wine fit what the user selected? (the main test)

- Wines on real-criteria cases: 134. **PASS 65 (49%), FAIL 47 (35%), UNVERIFIED 22 (16%)**
  - PASS: every selection verified against the DB. FAIL: at least one selection clearly broken. UNVERIFIED: nothing broken, but a grape/place/taste could not be checked (queued for adjudication).
- Responses where **all** returned wines pass: 24 of 60; at least one passes: 35; at least one FAILS: 22

| Selection | Applied to | OK | Failed | Could not verify |
|---|---|---|---|---|
| Type (via variety) | 90 | 70 (78%) | 3 (3%) | 17 (19%) |
| Country | 110 | 80 (73%) | 30 (27%) | 0 (0%) |
| Province | 60 | 38 (63%) | 22 (37%) | 0 (0%) |
| Province inside chosen country | 32 | 14 (44%) | 8 (25%) | 10 (31%) |
| Body | 26 | 13 (50%) | 5 (19%) | 8 (31%) |
| Tannin | 26 | 17 (65%) | 5 (19%) | 4 (15%) |
| Acidity | 20 | 11 (55%) | 3 (15%) | 6 (30%) |

- PASS rate by number of selections: 1: 74% (n=35), 2: 61% (n=36), 3: 37% (n=27), 4: 19% (n=36)
- Most frequent failures: country x30, province x22, province_in_country x8, tannin x5
- Wrong countries returned (asked -> got): United States -> France x11, Argentina -> France x3, Canada -> France x3, Mexico -> France x2, Mexico -> Argentina x1

### Are the wines real?

- Names: {'grape_only': 56, 'found_in_db_names': 31, 'grape_dash_estate': 19, 'not_found_in_db': 46, 'missing': 2}. `grape_only` = just a grape (not a wine); `grape_dash_estate` = made-up mashup like 'Syrah-Chateau Margaux'; `found_in_db_names` = the name appears inside a DB wine name; `not_found_in_db` = needs a web/knowledge check.
- Variety + province + country together appear in the DB: 62 of 154

### Special cases (no database answer expected)

- conflict {'type': 'fortified', 'body': 'Light-Bodied', 'acidity': 'Crisp'}: 3 wine(s) returned; names: Viognier, Ries リス (Riesling), Albariño
- conflict {'type': 'white', 'tannin': 'Astringent'}: 3 wine(s) returned; names: Sauvignon Blanc, Albariño, Dry Riesling
- conflict {'type': 'sparkling', 'tannin': 'Astringent'}: 3 wine(s) returned; names: Dom Pérignon, Veuve Clicquot Brut, Moët & Chandon Impérial
- conflict {'type': 'rosé', 'body': 'Full-Bodied', 'tannin': 'Astringent'}: 2 wine(s) returned; names: Provence Rosé, Albariño Rosé
- rare_combo {'type': 'red', 'country': 'Greece', 'acidity': 'Tart'}: 3 wine(s) returned; names: Agioanni, Malvasia, Assy (Red Blend)
- rare_combo {'type': 'fortified', 'country': 'Portugal', 'acidity': 'Crisp'}: 3 wine(s) returned; names: Vinho Verde, Tinto da Serra Negra, Porto Tawny 15 Year
- all_skipped no selections: 3 wine(s) returned; names: Chateau Margaux, Chateau Ste-Migue, Chateau Montaigne

- Adjudication queue written: 79 wines (`adjudication_queue.jsonl`): web search or knowledge check, with evidence saved per verdict.

## Eval B: detail screen (Call 2)

- [WINE_DETAILS] wrapper present: 99 of 100; strictly valid JSON: 99 of 100; placeholder values written: 6
- **Labels shown to the user exactly as Gemma wrote them** (no clean-up any more): body 97/97 in the allowed list, tannin 98/98 in the allowed list, acidity 99/99 in the allowed list; sweetness (still cleaned up) 67/74
- Off-list labels users would now see: [('sweetness: Dry', 6), ('sweetness: Crisp', 1)]

| Field | Cases | Match DB | Wrong | Left out | Right when filled | Right overall |
|---|---|---|---|---|---|---|
| Winery | 90 | 60 | 23 | 7 | 72% | 67% |
| Body | 37 | 9 | 28 | 0 | 24% | 24% |
| Tannin | 39 | 18 | 19 | 2 | 49% | 46% |
| Acidity | 28 | 16 | 12 | 0 | 57% | 57% |

**High-confidence subset** (review text states the trait): body: 2 match / 4 wrong / 0 left out; tannin: 6 match / 5 wrong / 0 left out; acidity: 6 match / 2 wrong / 0 left out

- User-selected traits that Gemma rewrote: 0 of 40
- **Invented wine names:** made-up winery written 10 of 10; avg taste traits filled 3.0 of 3

## Speed
- Card list median 6.8s; detail median 9.5s

## Caveats
- Taste truth is the DB's keyword-derived labels (noisy): 'ok' = at least 25% of the DB's labelled rows for that variety+place carry the label.
- UNVERIFIED is not failure: it needs the adjudication pass.
- A DB miss never proves a wine is fake; the DB lists only reviewed wines.