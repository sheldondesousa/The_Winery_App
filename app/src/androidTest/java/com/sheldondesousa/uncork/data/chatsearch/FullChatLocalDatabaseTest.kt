package com.sheldondesousa.uncork.data.chatsearch

import android.os.Build
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import com.sheldondesousa.uncork.data.reviews.WineReviewDatabaseInstaller
import com.sheldondesousa.uncork.data.reviews.WineReviewDataset
import kotlinx.coroutines.runBlocking
import org.junit.Assert.*
import org.junit.Assume.assumeTrue
import org.junit.Test
import org.junit.runner.RunWith
import java.io.File

/** Run only after explicitly loading the full index into this emulator's private storage. */
@RunWith(AndroidJUnit4::class)
class FullChatLocalDatabaseTest {
    @Test fun fullLocalIndexOpensWithAllSourcesAndValidatesReviewRecords() = runBlocking {
        assumeTrue(Build.FINGERPRINT.contains("generic") || Build.MODEL.contains("sdk_gphone"))
        val context = InstrumentationRegistry.getInstrumentation().targetContext
        assumeTrue(File(context.noBackupFilesDir, "chat-search/${ChatSearchDatabase.FULL_MANIFEST_NAME}").isFile)
        val ask = WineReviewDatabaseInstaller(context).ensureInstalled()
        val full = WineReviewDatabaseInstaller(context, WineReviewDataset.ChatFull).ensureInstalled()
        assertNotEquals(ask.absolutePath, full.absolutePath)
        // A new installer emulates a later app launch; the pinned source must remain byte-identical.
        WineReviewDatabaseInstaller(context, WineReviewDataset.ChatFull).ensureInstalled()
        assertEquals(WineReviewDataset.ChatFull.sha256,
            com.sheldondesousa.uncork.model.ChatEmbeddingModel.sha256(full))
        val index = ChatSearchDatabase(context)
        assertTrue(index.prepare())
        assertTrue(index.fullCoverage)
        assertEquals(153809, index.recordCount)
        assertEquals(ChatIndexManifest.fullTypes, index.sourceTypes)
        var matches = 0
        index.scan(ChatSearchFilters(countries = listOf("france"), grapes = listOf("chardonnay"), minRating = 90,
            sourceType = "wine_review")) { document, _, hash ->
            assertEquals("France", document.country)
            assertTrue(document.rating!! >= 90)
            if (matches < 3) assertNotNull(index.currentRecord(document, hash))
            matches++
        }
        assertTrue(matches > 0)
        assertTrue(File(context.noBackupFilesDir, "chat-full-sources/knowledge/wineries_directory.csv").isFile)
    }
}
