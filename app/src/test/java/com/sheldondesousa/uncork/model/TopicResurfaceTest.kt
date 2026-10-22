package com.sheldondesousa.uncork.model

import com.sheldondesousa.uncork.data.knowledge.GrapeProfileInternal
import kotlinx.coroutines.runBlocking
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.File

class TopicResurfaceTest {
    private val knowledge = GrapeProfileInternal.fromJsonLines(File("src/main/assets/knowledge/grape_profile_internal.jsonl").readText())

    @Test
    fun aTopicBroughtBackAfterSeveralTurnsIsSentAgain() = runBlocking {
        val extras = WineAskExtras(knowledge, ownGrapes = setOf("Merlot"), ownVariety = listOf("Merlot"), loadReviews = { _, _ -> null })
        val first = extras.lookup("Tell me about Syrah")
        assertNotNull(first.context)
        // Asked again straight away, it is still fresh in the conversation.
        assertEquals(AskLookupOutcome.ALREADY_IN_CONVERSATION, extras.lookup("Tell me about Syrah").outcome)
        repeat(GemmaConversationResponder.RESURFACE_FACTS_AFTER_TURNS) { extras.lookup("hello") }
        val again = extras.lookup("Tell me about Syrah")
        assertTrue(again.context?.contains("Grape_Profile_Internal") == true)
    }
}
