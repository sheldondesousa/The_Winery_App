package com.sheldondesousa.uncork.data.chatsearch

import android.os.Build
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import com.sheldondesousa.uncork.data.reviews.WineReviewDatabaseInstaller
import kotlinx.coroutines.runBlocking
import org.json.JSONArray
import org.junit.Assert.*
import org.junit.Assume.assumeTrue
import org.junit.Test
import org.junit.runner.RunWith

/** Uses source records only; no embedding model initialization or physical-device installation. */
@RunWith(AndroidJUnit4::class)
class ChatCurrentSourcesTest {
    @Test fun allFiveSourceTypesResolveAgainstOfflineFingerprintsAndRejectStaleMatches() = runBlocking {
        assumeTrue(Build.FINGERPRINT.contains("generic") || Build.MODEL.contains("sdk_gphone"))
        val instrumentation = InstrumentationRegistry.getInstrumentation()
        val context = instrumentation.targetContext
        WineReviewDatabaseInstaller(context).ensureInstalled()
        val fixtures = instrumentation.context.assets.open("chat_search_source_contracts.json").bufferedReader().use { JSONArray(it.readText()) }
        val sources = ChatCurrentSources(context)
        val index = ChatSearchDatabase(context)
        for (i in 0 until fixtures.length()) {
            val fixture = fixtures.getJSONObject(i)
            val type = fixture.getString("source_type"); val id = fixture.getString("source_record_id")
            val hash = fixture.getString("source_hash")
            val current = sources.resolve(type, id)
            assertNotNull("Could not resolve $type:$id", current)
            assertEquals("Source fingerprint mismatch for $type:$id", hash, ChatSourceFingerprint.of(current))
            val meta = fixture.getJSONObject("metadata")
            fun field(key: String): String? = if (meta.isNull(key)) null else meta.optString(key)
            val document = ChatSearchDocument("test:$i", type, id, wineName = field("wine_name"), winery = field("winery"),
                grape = field("grape"), country = field("country"), province = field("province"), subRegion = field("sub_region"),
                rating = if (meta.isNull("rating")) null else meta.getInt("rating"), searchText = "unused search copy")
            assertNotNull(index.currentRecord(document, hash))
            assertNull("Changed records must never use the search copy", index.currentRecord(document, "stale-hash"))
            assertNull("Copied metadata must match the actual source", index.currentRecord(document.copy(country = "wrong country"), hash))
            assertNull(index.currentRecord(document.copy(province = "wrong province"), hash))
        }
        assertNull(sources.resolve("wine_review", Long.MAX_VALUE.toString()))
        assertNull(sources.resolve("grape_profile", "missing-source-record"))
    }
}
