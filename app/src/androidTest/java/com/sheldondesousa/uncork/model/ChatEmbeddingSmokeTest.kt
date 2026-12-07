package com.sheldondesousa.uncork.model

import android.os.Build
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import kotlinx.coroutines.runBlocking
import org.junit.Assert.*
import org.junit.Assume.assumeTrue
import org.junit.Test
import org.junit.runner.RunWith

/** Opt-in, emulator-only: downloads the separate 165 MB Chat model; never opens or resets Ask. */
@RunWith(AndroidJUnit4::class)
class ChatEmbeddingSmokeTest {
    @Test fun realModelMatchesCuratedNotesAndReloadsIndex() = runBlocking {
        assumeTrue(InstrumentationRegistry.getArguments().getString("chatEmbeddingSmoke") == "true")
        assumeTrue(Build.FINGERPRINT.contains("generic") || Build.MODEL.contains("sdk_gphone"))
        val context = InstrumentationRegistry.getInstrumentation().targetContext
        val model = ChatEmbeddingModel(context)
        if (!model.isReady()) model.download { }
        val search = ChatEmbeddingSearch(context, model)
        search.prepare()
        assertTrue("The complete precomputed index must be packaged", search.available)
        assertNull(search.search("crisp citrus wine with grilled fish")) // off until enabled
        search.enabled = true
        val result = search.search("crisp citrus wine with grilled fish")
        assertNotNull("Food and flavour paraphrase should find curated notes", result)
        assertTrue(result!!.contains("VERIFIED CHAT SEARCH RESULTS"))
        assertNull("Unrelated questions must not retrieve wine notes", search.search("How do I repair a bicycle tyre?"))
        val reloaded = ChatEmbeddingSearch(context, model)
        reloaded.prepare()
        reloaded.enabled = true
        assertEquals("Cached index must preserve retrieval", result, reloaded.search("crisp citrus wine with grilled fish"))
    }
}
