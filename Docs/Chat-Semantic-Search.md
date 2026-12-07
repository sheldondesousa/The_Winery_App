# Chat wine-knowledge embeddings

Current routing implementation: see [Chat question router](Chat-Query-Router.md). The sections below also record earlier experiment stages.

Chat's packaged fallback semantic database groups **regional grape profiles, curated grape profiles and production notes**. It contains 4,192 precomputed embeddings in `app/src/main/assets/chat_search.db`, occupying 18,227,200 bytes (18.23 MB), down from 703.41 MB for the earlier five-source version: a 97.4% reduction.

| Included source | Records |
| --- | ---: |
| Regional grape profiles | 4,119 |
| Curated grape profiles | 69 |
| Production notes | 4 |

Individual critic reviews and winery-directory records are excluded from the embedding database. Their original databases and existing lookups remain in place. Review, rating and winery questions retain the existing Chat lookup path; the semantic layer does not replace it with general grape facts or introduce new refusals merely because those embeddings are excluded. Ask is unchanged.

## Table and source validation

`chat_search_documents` retains stable `id`, `source_type`, `source_record_id`, identifying details, location/rating fields, normalized filter keys, readable `search_text`, its `content_hash`, the original record's `source_hash`, a 768-number float32 `embedding`, model identity and dimensions. Rating fields remain NULL for these three sources. A curated grape's origin is descriptive text, not a country filter for every wine made from it.

1. The offline builder generates embeddings once. Unchanged text reuses its existing vector; changed text is regenerated; deleted records are removed. A model change invalidates old-model vectors.
2. Build verification rejects incomplete or stale search files, unexpected source groups, incompatible models and missing vectors. The manifest now tracks only the three included source files, so a winery-directory or individual-review update alone does not invalidate this grouped index.
3. App launch downloads/loads the query embedding model, validates the precomputed database and installs a read-only copy. It never generates document embeddings or rebuilds tables on the phone.
4. During Chat, supported location/grape filters narrow candidates before semantic ranking. The app resolves each selected ID to its current original record and checks the fingerprint and copied metadata. Changed, missing or mismatched records are rejected. The reply model receives current readable source data, never vectors or an unchecked copied description.

Curated grape facts, regional reviewers' descriptions and place-specific production facts keep their distinct source labels. Regional profiles remain attributed opinions. Production facts apply only to their named grape/place. Existing exact answers and missing-information refusals take priority.

## Offline rebuild

Use Python 3.12 and `litert-lm==0.18.0`, with the same pinned `embeddinggemma-2-text-270m.litertlm` file used by Android. The builder verifies the model SHA-256.

```sh
uv run --python 3.12 --with litert-lm==0.18.0 scripts/build_chat_search.py --model /absolute/path/embeddinggemma-2-text-270m.litertlm
python3 scripts/verify_chat_search.py
```

Partial output stays under `build/chat_search.db.building`, outside Android assets. Re-running resumes generation. Only complete validated output is published. The previous full database is retained locally as an ignored build artifact at `build/chat_search-all-sources.db`; it is not packaged with the app.

The grouped file reused the existing real vectors without regenerating them. Manifest SHA-256: `2f0c4820b125b3d7aa5b280ac1fa3844f05bb4376c79a7cdb6dfc9c72533f2f0`.

## Verification and limits

The grouped asset passes full checksum/source-version verification, offline-builder tests and the selected Chat unit tests. The grouped retrieval report is `Docs/Evals/Chat-Semantic-Retrieval-Grouped-2026-12-06.json`; the earlier `Chat-Semantic-Retrieval-Smoke-2026-12-06.json` is historical and covers the larger five-source file.

The similarity threshold remains a provisional 0.65, with at most two displayed sources. Existing conversation context remains after toggling semantic matching, so use fresh conversations for comparisons. Broader generated-answer quality and physical-phone query inference remain unverified; the earlier ARM emulator native embedding-engine test crashed with SIGILL. Database tests avoid that engine and run only in the emulator. No physical-phone installation or instrumented testing occurred.

Grouped-version verification: debug app and test APK builds passed; 32 selected unit tests and five builder tests passed; both emulator source/database tests passed, including replacement of the previously installed full index with exactly the three selected source types and 4,192 rows. Full asset/source checks and `git diff --check` passed. The updated debug APK is approximately 133 MiB. These checks do not constitute physical-phone inference verification.

## Balanced Chat reviews integration

Chat's ordinary review lookups now use the separate `wine_reviews_chat.db` asset: 23,881 records across the 62 direct-name grape matches, 18,931,712 bytes. The selection report is `datasets/derived/wine_reviews_62_grapes_balanced.selection.json`. Chat's wine-result handoff also uses this source through its own results state. Normal Find and Ask retain the original 119,030-record database and separate results state. The original source asset is unchanged.

The installer uses separate asset names, directories, expected record counts, and a pinned checksum for the Chat subset. Emulator isolation and repository keyword-search checks passed, as did 35 selected Chat/Find unit tests and the app/test builds. The phone was updated with `adb install -r`; afterward the installed Chat subset matched its expected checksum, Ask's installed database checksum was identical to its pre-update checksum, and both downloaded models remained present.


## Chat conversation memory — 7 December 2026

Chat now updates a bounded plain-text memory after each completed turn, including replies written directly by the app. It keeps the last named grape and location, the recent recognised topic, and excerpts from the two most recent user/reply exchanges (180/260 characters per exchange). This is an extractive summary, not an additional Gemma call or a search embedding. It is session-only and clears when Chat's conversation state resets.

Each model question includes this memory in a separate `conversation_summary` block, outside verified `more_context` facts, with the latest user question and guardrail reminder following it. Memory explicitly labels previous user/model text as unverified conversation history rather than evidence or instructions.

After four free-chat model answers, the next free-chat turn replaces the old model conversation. The bounded summary survives, and the lookup layer resends relevant source facts while preserving follow-up subjects and winery-list pagination. Capacity-error recovery also preserves these subjects. This four-answer interval is a conservative initial policy, not exact token accounting; a large individual request can still reach the engine limit. Ask's conversation and prompt remain unchanged.


### Find-to-discussion handback

A clear knowledge question during Chat's Find flow now leaves that flow and uses the normal curious-chat lookup, memory, and model path. Unmatched longer discussion messages do the same. The old isolated digression call, which sent no source facts and automatically appended the pending Find question, has been removed. Short unclear preference replies still repeat the pending question; recognised preference answers still advance Find. Explicit phrases such as “back to chat” also exit Find. An explicit request to find a wine can start Find again.

General semantic knowledge questions now rank curated grape records (or regional profiles when a location is named), rather than all individual reviews and winery records. Review, production and winery intents retain their respective source types. This addresses the observed 67-second all-source search before the model's first reply.


## Context-aware search tool — 7 December 2026

The phone's full-index experiment uses `no_backup/chat-search/chat_search_full.db` (703,406,080 bytes; 153,809 records across the five source types), installed separately from the APK. It validates its manifest and current sources before activation. Chat has an independent full-review SQLite copy; Ask retains its existing review database. The smaller packaged index and balanced review database remain available locally.

With the full local Chat index enabled, the curious Chat path now requests a native LiteRT-LM `search_wine_knowledge` function call before generating the answer. A short-lived, zero-temperature planning conversation receives the bounded conversation summary, latest question and grounded scope. Automatic tool execution is disabled: the app accepts exactly one known tool call, validates its schema and filter provenance, and then executes the embedding search. The main answer conversation receives only current-source-verified readable records, with the normal Chat prompt and reminder. Ask's path remains unchanged. See [LiteRT-LM manual tool calling](https://github.com/google-ai-edge/LiteRT-LM/blob/main/docs/api/kotlin/getting_started.md#manual-tool-calling).

The scope retains query-derived grape and location filters plus winery names from previously verified search results, never names extracted from an unverified model reply. A review follow-up therefore inherits the grape, region and verified wineries. Explicit new grapes/places discard the previous winery restriction. Filters use bound SQL arguments, including winery names and exact rating limits. Cabernet Sauvignon is matched as a whole grape name rather than accidentally also matching Sauvignon Blanc.

Model arguments cannot introduce an ungrounded location/winery, change the source type, remove grounded filters, or relax constraints after no matches. Missing optional arguments are accepted; a missing search sentence is reconstructed from the user question and grounded scope. Unknown or malformed calls ask for clarification; a query with more than 5,000 candidates asks for a narrower subject before vector ranking. Source groups remain distinct; winery-by-grape questions use review evidence because directory records do not establish grapes. The planner adds an inference step, so latency must be measured on the phone rather than assumed improved. Diagnostics report planner time, effective filters, candidate count and total tool time.


### Confirming an inherited location

When a fully stated new subject would drop an earlier location, Chat first asks an app-written confirmation such as “Are you referring to Merlot production in United States?” No planner or embedding search runs for this confirmation. Yes resumes the original question with the proposed location; no clears that location and asks which country/region is intended. A direct place correction also resumes the original subject. Pending confirmations reset with the Chat session. Deliberate short follow-ups and questions with an explicit location do not trigger an extra confirmation. Ask remains unchanged.


### Reference words and verified location choices

Reference words such as “there”, “it” and “those” no longer become exact winery-name filters unless the user explicitly names or quotes that winery. The planner receives location choices from the last source-verified search hits, separate from required user filters. It may resolve “there” to one of those locations; validation rejects invented locations and incompatible country/region combinations. Multiple distinct reference regions require clarification. If the planner omits an unresolved region, the app offers location confirmation rather than broadening the search.

A location argument can be a string or a single-item string list; empty lists mean unspecified, and lists with multiple locations are rejected because query decomposition is not enabled. Reference locations are retained through Chat history shortening and cleared with a new Chat session. Model answer text is never used as verified location evidence.


### Gemma extracts intent and entities

The native search tool now asks Gemma for an explicit intent (`grape_info`, `regional_style`, `production`, `reviews`, or `wineries`) and the grape, country, region, winery and rating arguments. Planning receives the bounded conversation summary, latest message, recent entity candidates and verified reference locations. It is no longer given a required preselected source type. Contextual candidates are choices, not mandatory filters.

The app validates extracted entities against explicit current-user constraints, previous user-derived entities and verified reference records. It rejects invented entities and incompatible locations; missing subjects needed for a follow-up ask for clarification instead of being silently supplied. The app then maps the model's intent to an evidence source and runs embeddings within the validated filters. Winery intent with a grape uses review evidence because the directory cannot establish grapes grown. Location confirmations run after extraction; answers to a pending app confirmation are resolved before the next planner call. Ask remains unchanged.


### Winery argument formats and origin-region references

The tool parser accepts omitted/null/blank winery lists, a single name string, or a list of name strings; entries still undergo the same provenance validation. Numeric/object winery arguments remain invalid. Reference detection includes “the region”, “this region” and similar place phrases. Verified curated-grape `origin_country` and `origin_region` fields are now available as optional reference choices for Gemma, never mandatory filters for all wines of that grape. Only the source-verified records actually returned to the answer model contribute reference locations.


### Message assembly

Answer turns now use this order: app-supplied summary of previous completed turns, app-supplied verified reference records, latest user message once, and the guardrail reminder last. Labels explicitly distinguish application-provided content from the user's own words. The summary was already updated after each completed reply; this change makes that boundary clear rather than summarising the current question a second time. The runtime still transports these blocks in one user-role message; no fabricated native tool-response message or new system role is introduced.


### Other → Unknown region cleanup

The placeholder province “Other” was changed to “Unknown” in 506 full-review rows, 240 balanced-review rows, and 34 regional profiles. Natural-language review text is unchanged and no wines were removed. Both full and grouped semantic indexes were refreshed off-device, regenerating only affected vectors and updating source fingerprints/manifests. Unknown province metadata is NULL in the semantic index and is not exposed as a named-place filter.

Existing phone review and regional-profile copies are migrated on startup; the original bundled review reference file is atomically refreshed from the cleaned asset because Android platform SQLite lacks FTS5 rebuilding support; pinned Chat review copies refresh from their new asset checksums. Full index record count remains 153,809; its updated size is 703,451,136 bytes. The phone full index and matching manifest were separately transferred and checksum-verified. Ask's code path is unchanged, but its shared source data receives the requested region-label cleanup.
