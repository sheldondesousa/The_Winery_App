package com.sheldondesousa.uncork.data.chatsearch

import org.json.JSONArray
import org.json.JSONObject
import org.junit.Assert.*
import org.junit.Test
import java.io.File

class ChatIndexManifestTest {
    private fun grouped() = JSONObject(File("src/main/assets/chat_search_manifest.json").readText())
    private fun full() = grouped().apply {
        put("source_types", JSONArray(ChatIndexManifest.fullTypes.toList()))
        getJSONObject("sources").put("wine_reviews.db", "0".repeat(64)).put("knowledge/wineries_directory.csv", "0".repeat(64))
        put("records", 153809); put("bytes", 703406080)
    }
    private fun rejected(manifest: JSONObject, full: Boolean) {
        try { ChatIndexManifest.validate(manifest, full); fail("Expected manifest rejection") }
        catch (_: IllegalStateException) { }
    }
    @Test fun groupedAndFullCoverageCannotBeConfused() {
        assertEquals(ChatIndexManifest.groupedTypes, ChatIndexManifest.validate(grouped(), false))
        assertEquals(ChatIndexManifest.fullTypes, ChatIndexManifest.validate(full(), true))
        rejected(grouped(), true)
        rejected(full(), false)
    }
    @Test fun incompatibleModelOrIncompleteFileIsRejected() {
        rejected(full().put("model_sha256", "wrong-model"), true)
        rejected(full().put("complete", false), true)
        rejected(full().put("sha256", "not-a-checksum"), true)
    }
    @Test fun missingOrUnexpectedSourceCannotBeLoadedFromLocalStorage() {
        val missing = full(); missing.getJSONObject("sources").remove("wine_reviews.db"); rejected(missing, true)
        val extra = full(); extra.getJSONObject("sources").put("../../private-file", "0".repeat(64)); rejected(extra, true)
    }
}
