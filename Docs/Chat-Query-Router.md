# Chat question router

## Before this change

Chat used a separate short Gemma conversation to extract intent/entities into a native function call. App code validated arguments and mapped intent to a source, then ranked stored document vectors and verified each original source record. The answer conversation received previous-turn memory, source-verified rows, the latest message and a reminder. Memory retained two bounded user/reply excerpts plus recognised topics/entities; model history shortened after four model answers.

The active full SQLite index stores `source_type` with exactly these values:

| Source | Records | Route meaning |
| --- | ---: | --- |
| `grape_profile` | 69 | Curated general grape identity, origin and traits |
| `regional_profile` | 4,119 | Location-specific grape style inferred from reviewer wording |
| `production` | 4 | Recorded winemaking methods for named grapes/places |
| `wine_review` | 119,030 | Individual bottle reviews, tasting opinions and points |
| `winery` | 30,587 | Directory names and locations only |

The full 153,809-row index is installed separately in private phone storage. If missing or invalid (including source/model checksum mismatch), the existing loader selects the packaged 4,192-row fallback containing `grape_profile`, `regional_profile` and `production`. No database, document vector or manifest was changed for this router implementation.

## New flow

1. A referential/short follow-up with useful prior context gets one short Gemma rewrite into a standalone question. A standalone question skips this call. Only completed turns and verified reference locations are supplied. Gemma does not select a database in this mode.
2. EmbeddingGemma embeds the question. `QueryRouter` compares it with 15 example-question vectors for each of the five sources and scores each source by the mean of its top three cosine similarities.
3. Initial configurable constants: `HIGH_CONF=0.65`, `LOW_CONF=0.45`, `MARGIN=0.04`. A high, separated winner selects one source; scores within the margin select the best two; low or intermediate unresolved confidence asks for clarification. These values have not been calibrated with evals.
4. SQL applies a source label and supported entity filters before vector ranking. Directory rows have no grape column evidence, so a grape constraint is not applied to that source and the answer may not claim grape production from directory data. General curated profiles have no geographic metadata filter; their origin remains reference text.
5. Results alternate between selected sources for close calls, up to five total verified records. Fewer are returned if fewer exist. Every row is source-labelled and checked against the current originals. Searches exceeding 5,000 candidates ask for a narrower subject rather than running a broad expensive scan.
6. Gemma writes the answer from history and those records under the existing scope/guardrail rules. Missing answers must be acknowledged. Pairing questions remain out of answer scope despite their inclusion as review-intent examples.

If a fallback-selected route uses labels absent from the fallback index, the app uses the existing fallback lookup unchanged. If all chosen labels are supported, source filters work without changing that database.

## Routing example cache

Edit `app/src/main/assets/router_examples.json`. Only these 75 question vectors are generated on-device; document vectors are never regenerated. The private binary cache key includes the examples-file SHA, embedding-model SHA and query-prefix version. Unchanged files reuse the cache; changed/missing/incomplete cache files regenerate the examples. A shared query embedding engine avoids reopening the model every question. No routing or retrieval network calls are made.

The fifth route overlaps curated grapes, but remains separate initially because it is location-specific, opinion-based evidence. Its examples are:

- How do reviewers describe Merlot in Bordeaux?
- What is Chardonnay like in Burgundy according to enthusiasts?
- Describe the regional style of Pinot Noir in Oregon.
- What body do reviewers describe for Malbec from Mendoza?
- How tannic is Cabernet Sauvignon from California according to reviews?
- What acidity is reported for Riesling in Germany?
- What flavours do enthusiasts associate with Syrah in Rhône?
- Describe Sauvignon Blanc in Marlborough from reviewer summaries.
- What is the consumer-described style of Tempranillo in Rioja?
- How do wine enthusiasts describe Italian Sangiovese?
- Summarise the regional profile of Merlot in France.
- What flavour notes are typical in reviews of Australian Shiraz?
- What is Chardonnay like in California compared with Burgundy?
- How many reviews support this regional grape profile?
- What body tannin and acidity are recorded for this grape in this region?

Keep separate initially; consider merging the two grape routes only if later evidence shows persistent ambiguity and no benefit from separating factual and reviewer-derived context.

## Feature flag and debug visibility

`ChatRoutingConfig.USE_LLM_ROUTING=false` defaults to the embedding router. Debug Chat includes a persistent toggle back to Gemma routing. The old function-calling path remains available with its existing validation and filters.

Search details shows the latest 30 local debug traces: original/rewritten question, all route scores, confidence, chosen labels, active/fallback DB, effective filters, retrieved IDs, failures and timings. Router average includes question embedding and scoring, excluding one-time cache creation, rewrite, retrieval and answer generation; those are logged separately. Trace data stays on the device and is only written in debug builds.

## Verification and excluded work

Focused synthetic-vector algorithm checks cover top-three averaging, thresholds, close calls and clarification. Existing integration checks and APK compilation also run. These are implementation checks, not a labelled-question routing eval. No 50-question dataset, accuracy report, two-mode eval comparison or eval-based tuning was created or run, as requested. Latency from ordinary manual/device turns is available independently in Search details.

Next adjustments should be driven by observed debug misses: add examples expressing the missing question type, reduce entity-name bias in examples, and revisit the overlap between regional profiles and reviews. Do not tune thresholds from an invented accuracy claim.


## Observed phone smoke-test latency

On 7 December 2026, five ordinary manual turns averaged **168.6 ms** for question embedding plus source scoring (119, 94, 77, 467 and 86 ms). The 467 ms turn included lazy query-engine initialisation after an app update. This is not an accuracy eval or a latency guarantee. One initial vague rewrite was corrected by supplying clearly named verified regions and a tighter minimal prompt; routing thresholds were not changed.

The final follow-up rewrote “Any wineries in the region?” to “What wineries exist in Bordeaux?”, selected only `winery`, and retrieved five source-verified Bordeaux directory rows. That turn spent 2,974 ms rewriting, 86 ms routing and 645 ms retrieving; total lookup was 4,108 ms. Answer generation is additional. The 230,547-byte example cache retained its original modification time across the update, confirming reuse without re-embedding. Both embedding DBs and manifests remained byte-for-byte unchanged from the task baseline.


## Regional production inheritance

The source stores country-level production steps separately from region-specific overrides. A Bordeaux-filtered Merlot hit previously returned only the Bordeaux role/style/blending row, omitting France-level harvest and fermentation steps. After raw-hit source verification, Chat now uses the existing production hierarchy resolver to render parent facts alongside regional overrides. Each inherited step names its originating place, and the payload lists supporting record IDs. Cached raw rows and fingerprints are not mutated. The source filter, embedding DBs and their manifests remain unchanged; Ask already uses this inheritance resolver and is not modified.


## Spelling confirmation and replacement corrections

Chat checks close grape/place names against the current catalogue before search. A unique single-edit or adjacent-transposition match (for example `Roija` → `Rioja`) asks “Did you mean Rioja?” with Yes/No replies. No search/model answer runs for this prompt. Rejection asks for user-supplied spelling; there is no automatic substitution. Ordinary question words and already-known names are excluded from suggestions, and tied matches are not guessed.

An explicit “I meant …” correction or an accepted suggestion replaces the superseded question/reply exchange in the visible chat. The superseded completed turn is removed from the bounded summary; pending spelling questions are not recorded as factual turns. The persistent answer conversation and retrieval references reset so stale entities cannot continue influencing the corrected request. Earlier unrelated exchanges remain visible and the valid preceding summary is retained.

Gemma rewriting must preserve explicit latest entities and question type. Code checks the rewrite; if it replaces Rioja with Rueda, adds unrelated explicit entities to a complete question, or invents production/history as a new topic, the rewrite is rejected and the user's complete question is used. The original database files, cached routing example vectors and Ask flow are unchanged. Ordinary words such as “history” require explicit naming/quotation before being treated as winery names.


Device smoke check: “tell me about roija” produced the app-written “Did you mean Rioja?” prompt without searching. Accepting Yes searched “tell me about Rioja”, applied the `rioja` directory filter, retrieved Rioja winery rows, and replaced the original typo/confirmation exchange in visible Chat. The earlier misspelling was absent from the resulting transcript. This is a focused functional check, not a routing accuracy eval.
