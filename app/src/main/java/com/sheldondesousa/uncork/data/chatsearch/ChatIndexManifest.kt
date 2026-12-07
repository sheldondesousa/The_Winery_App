package com.sheldondesousa.uncork.data.chatsearch

import com.sheldondesousa.uncork.model.ChatEmbeddingModel
import org.json.JSONObject

/** Both indexes use the same model space; full indexes are installed separately from the APK. */
internal object ChatIndexManifest {
    val groupedTypes = setOf("grape_profile", "regional_profile", "production")
    val fullTypes = groupedTypes + setOf("wine_review", "winery")
    val groupedAssets = setOf("knowledge/grape_profile_internal.jsonl", "grape_profile_kaggle_extracted.json", "knowledge/french_wine_production.json")
    val fullAssets = groupedAssets + setOf("wine_reviews.db", "knowledge/wineries_directory.csv")

    fun validate(manifest: JSONObject, full: Boolean): Set<String> {
        check(manifest.getBoolean("complete")) { "Chat index is incomplete" }
        check(manifest.getString("model_sha256") == ChatEmbeddingModel.SHA256 && manifest.getInt("dimensions") == 768) {
            "Chat index uses a different embedding model"
        }
        val types = manifest.getJSONArray("source_types").let { a -> (0 until a.length()).map { a.getString(it) }.toSet() }
        check(types == if (full) fullTypes else groupedTypes) { "Unexpected Chat source group" }
        check(manifest.getJSONObject("sources").keys().asSequence().toSet() == if (full) fullAssets else groupedAssets) {
            "Missing or unexpected source fingerprints"
        }
        val sha = Regex("[a-f0-9]{64}")
        check(sha.matches(manifest.getString("sha256")))
        val sources = manifest.getJSONObject("sources")
        for (asset in sources.keys()) check(sha.matches(sources.getString(asset)))
        check(manifest.getLong("bytes") > 0 && manifest.getInt("records") > 0)
        return types
    }
}
