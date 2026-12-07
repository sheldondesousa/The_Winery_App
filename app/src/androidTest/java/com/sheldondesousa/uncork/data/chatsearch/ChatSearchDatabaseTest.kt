package com.sheldondesousa.uncork.data.chatsearch

import android.os.Build
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import kotlinx.coroutines.runBlocking
import org.junit.Assert.*
import org.junit.Assume.assumeTrue
import org.junit.Test
import org.junit.runner.RunWith

/** Tests the complete packaged SQLite asset without starting the native embedding engine. */
@RunWith(AndroidJUnit4::class)
class ChatSearchDatabaseTest {
    @Test fun packagedVectorsRespectExactFiltersAndResolveToCurrentSourceRecords() = runBlocking {
        assumeTrue(Build.FINGERPRINT.contains("generic") || Build.MODEL.contains("sdk_gphone"))
        val context = InstrumentationRegistry.getInstrumentation().targetContext
        val index = ChatSearchDatabase(context, preferFull = false)
        assertTrue("Precomputed Chat database must be packaged", index.prepare())
        var count = 0
        index.scan(ChatSearchFilters(countries = listOf("france"), grapes = listOf("chardonnay"),
            sourceType = "regional_profile")) { document, vector, hash ->
            assertEquals("France", document.country)
            assertEquals("Chardonnay", document.grape)
            assertNull(document.rating)
            assertEquals(768, vector.size)
            assertTrue(vector.all { it.isFinite() })
            if (count < 3) assertNotNull("A selected regional profile must match its original source", index.currentRecord(document, hash))
            count++
        }
        assertTrue("Expected French Chardonnay regional profiles", count > 0)
        val counts = mutableMapOf<String, Int>()
        index.scan(ChatSearchFilters()) { document, _, _ -> counts[document.sourceType] = (counts[document.sourceType] ?: 0) + 1 }
        assertEquals(mapOf("grape_profile" to 69, "regional_profile" to 4119, "production" to 4), counts)
        var inventedSubRegions = 0
        index.scan(ChatSearchFilters(sourceType = "wine_review")) { _, _, _ ->
            inventedSubRegions++
        }
        assertEquals("Excluded review embeddings must not reappear", 0, inventedSubRegions)
    }
}
