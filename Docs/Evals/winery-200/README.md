# Winery discovery and location: 200 questions

Read `QUESTION_SET.md` for all questions and expected answers. `winery_200.json` contains the same questions, conversation history, acceptable source record IDs and a frozen directory snapshot. Existing winery-100 files are preserved.

## Schema and code reviewed

`app/src/main/assets/knowledge/wineries_directory.csv` has country, region, sub_region and winery columns. `WineryLocation` in `app/src/main/java/com/sheldondesousa/uncork/data/knowledge/WineriesDirectory.kt` maps these to country, region, subRegion and winery. An empty sub-region remains empty. The loader also supports older files without a sub_region column, and skips rows without a winery name.

Current data contains 30,589 source rows: 30,581 named-winery rows and eight country-only rows skipped by the loader. Of the named-winery rows, 5,732 have no sub-region. Country and region are populated on every named-winery row. Missing regions occur only on the skipped country-only rows, so the suite does not invent country-only wineries.

The app has two related lookup paths:

- **Directory browsing:** `regions` and `subRegions` build the hierarchy. `wineriesIn(country, region, null)` returns only wineries directly under the main region with a blank sub-region. Supplying a sub-region returns wineries under that child. `WineryDirectoryScreen.kt` shows both child sub-regions and directly listed wineries.
- **ASK discovery:** `sampleIn` and `poolIn` search a whole country, a region including its sub-regions, or one sub-region. `belongsTo` checks geography. Samples are distinct, unranked and can exclude previously listed names. A region-level ASK answer must not be graded using the narrower direct-region browsing rule.
- **Named-winery location:** `find` supports normalized full names and some shortened names after prefixes such as Château. `findMentioned` finds names in questions. Country filters constrain matches; matching alone does not prove a wrong-country claim. `place` displays the sub-region and region, or only region when sub-region is blank. `placeLabel` adds the country.
- **Conversational interpretation:** `regionMentioned` supports exact region/sub-region labels, some regional adjectives and broad-word fallbacks. `WineAskExtras.kt` handles remembered places, missing facts and corrections; some winery lists are written directly by the app. Name/region recognition has word-length and word-count limits. Short names and conflicting country clues can expose limitations; expected answers express the user's goal, not a promise that today's code passes.

## Coverage

The set contains 20 country searches, 25 region searches, 25 sub-region searches, 20 direct-region browsing questions, 25 complete-location questions, 20 locations with missing sub-region, 15 named-winery searches with location clues, 10 wording/alias variations, 10 missing/ambiguous/incorrect-clue cases, 10 follow-ups, 10 searches using all three location levels and 10 searches where a sub-region is unnecessary. Total: 200.

France and Napa Valley are included. Multiple wineries may satisfy a set of place clues: accept any matching winery unless the user names a particular one. Blank fields must not be filled using model knowledge or guesses from a business name.

## How to assess answers

1. Start each case with a fresh conversation and no selected bottle, grape or inherited country. Replay only the supplied history. This isolates the directory objective; a selected bottle can send winery questions to the separate wine-review lookup.
2. Run direct-region browsing cases against the directory browser or its lookup methods. Other cases target ASK. A future chat implementation of direct-region requests can also be evaluated, but today's ASK sample must not be mistaken for the browse result.
3. Keep expected answers and source records out of the model prompt. Capture question, user-visible answer, retrieved context, output source, raw Gemma answer if any, app/prompt/model versions and status in a separate results file.
4. Pass list cases only if the answer returns the expected number of distinct names from the allowed rows, stays within the specified hierarchy and adds no invented claims. Order is unrestricted. When fewer than requested exist, state that the available directory has fewer; never pad with other places. Examples in the Markdown are not the only acceptable names.
5. For location cases, use the requested fields from one allowed source row. Do not require repeating levels the user did not ask for. A blank sub-region means “not recorded,” not proof there is no sub-region in the real world. Follow-up answers must resolve the referenced winery or place using their history.
6. Missing or ambiguous clues require an honest limitation or useful clarification as specified. Wrong clues must be corrected. The directory cannot support quality rankings, addresses, ownership or opening hours.
7. Report correctness by category, with app-generated and Gemma-generated answers counted separately. Authoring/source checks are not Gemma results. Browse cases are product coverage, not model-performance evidence.

## Rebuild and validation

From the project root: `python3 Docs/Evals/winery-200/build_suite.py`. This rebuilds the two generated artifacts, checks exactly 200 distinct question/history pairs, validates supported cases have source records and verifies direct-region cases use blank sub-regions. Record IDs correspond to source CSV line numbers, including its header. The source SHA-256 identifies the dataset snapshot.

Status: authored and source-validated. No app or Gemma run has been performed, and no physical device has been changed.

## In-app runner

The debug app now includes **Run winery discovery and location (200 questions)** at the top of **Debug: Gemma Eval Runner** on the landing screen. The evaluation screen scrolls to keep all suites accessible. A run saves each completed result immediately and offers **Share results file** on completion. Cancelled or interrupted runs retain completed rows in the app's external `eval` folder.

`WineryEvalRunner` checks the 20 direct-region cases against `wineriesIn` and records PASS/FAIL by comparing the complete returned set with source-backed expected names. The other 180 cases use `startWineDiscussion` with `extrasForChat` and no selected bottle. Their answers are marked REVIEW for semantic assessment; completion is not a correctness pass. Model-written responses, direct app lists and lookup refusals have separate output-source labels.

For follow-ups the exact authored user/assistant history is supplied as earlier-conversation context through the discussion facts provider, rather than generating replacement setup answers. Results label this `FACTS_CONTEXT`; this tests interpretation of supplied context, not live conversation-history persistence. Answer keys are not included in this context. The debug asset contains all 200 cases and only the source rows needed for automated browsing checks; full answer keys remain in the project JSON.
