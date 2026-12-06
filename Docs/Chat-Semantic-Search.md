# Chat wine-knowledge embeddings

Chat's current semantic database groups **regional grape profiles, curated grape profiles and production notes**. It contains 4,192 precomputed embeddings in `app/src/main/assets/chat_search.db`, occupying 18,227,200 bytes (18.23 MB), down from 703.41 MB for the earlier five-source version: a 97.4% reduction.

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
