# Chat EmbeddingGemma experiment

Chat uses Gemma 4 E2B for replies and EmbeddingGemma 2 Text 270M for semantic query matching. Ask remains on its existing path.

The design now uses a **precomputed SQLite search asset**, built off-device. App launch loads the embedding model and validates/copies the finished search database; it does not generate document embeddings. Source IDs and fingerprints ensure selected records match the current source data before those records are given to the reply model.

See [Chat-Semantic-Search.md](Chat-Semantic-Search.md) for the table, dataset coverage, offline builder, freshness checks and verification limits.
