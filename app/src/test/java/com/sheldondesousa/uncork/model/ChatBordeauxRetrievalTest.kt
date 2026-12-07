package com.sheldondesousa.uncork.model

import com.sheldondesousa.uncork.data.knowledge.*
import java.io.File
import kotlinx.coroutines.runBlocking
import org.junit.Assert.*
import org.junit.Test

class ChatBordeauxRetrievalTest {
    private fun asset(name: String) = File("src/main/assets/knowledge/$name").readText()
    private fun extras(): AskExtras = ChatSemanticExtras(WineAskExtras(
        chatFollowUps = true,
        knowledge = GrapeProfileInternal.fromJsonLines(asset("grape_profile_internal.jsonl")),
        loadProduction = { WineProduction.fromJson(asset("french_wine_production.json")) },
        loadWineries = { WineriesDirectory.fromCsv(asset("wineries_directory.csv")) },
        loadReviews = { _, _ -> null },
    )) { null }

    @Test fun bordeauxWineriesAfterCalifornia() = runBlocking {
        val e = extras()
        assertNotNull(e.wineryList("List wineries in California"))
        val answer = e.wineryList("List wineries in Bordeaux").orEmpty()
        assertTrue(answer, answer.contains("Bordeaux"))
        assertFalse(answer, answer.contains("California"))
    }
    @Test fun bareBordeauxContinuesMerlotProduction() = runBlocking {
        val e = extras()
        e.lookup("How is Merlot made?")
        val answer = e.lookup("Bordeaux")
        assertNull(answer.refusal)
        assertTrue(answer.context.orEmpty(), answer.context.orEmpty().contains("Cabernet Sauvignon"))
    }
    @Test fun bareBordeauxContinuesWineryListAfterCalifornia() = runBlocking {
        val e = extras()
        e.wineryList("List wineries in California")
        val answer = e.wineryList("Bordeaux").orEmpty()
        assertTrue(answer, answer.contains("Bordeaux"))
        assertFalse(answer, answer.contains("California"))
    }
    @Test fun correctedBurgundyContinuesWineryRequest() = runBlocking {
        val e = extras()
        e.lookup("do you know any wineries in Burdundy")
        val answer = e.wineryList("I meant in Burgundy").orEmpty()
        assertTrue(answer, answer.contains("Burgundy"))
        assertFalse(answer, answer.contains("Australia"))
    }
    @Test fun shorteningModelHistoryKeepsFollowUpSubjectAndRefreshesFacts() = runBlocking {
        val e = extras()
        e.lookup("How is Merlot made in Bordeaux?")
        e.refreshFacts()
        val answer = e.lookup("How is it made there?")
        assertNull(answer.refusal)
        assertTrue(answer.context.orEmpty(), answer.context.orEmpty().contains("Cabernet Sauvignon"))
    }
    @Test fun pluralMerlotsFindsCuratedFacts() = runBlocking {
        val answer = extras().lookup("I'm interested in Merlots")
        assertNull(answer.refusal)
        assertTrue(answer.context.orEmpty(), answer.context.orEmpty().contains("Merlot"))
        assertEquals("I'm interested in Merlot", answer.rewritten)
    }
    @Test fun merlotProductionInBordeaux() = runBlocking {
        val answer = extras().lookup("How is Merlot made in Bordeaux?")
        assertNull(answer.refusal)
        assertTrue(answer.context.orEmpty(), answer.context.orEmpty().contains("Cabernet Sauvignon"))
    }
    @Test fun bordeauxProductionAfterCalifornia() = runBlocking {
        val e = extras()
        e.wineryList("List wineries in California")
        val answer = e.lookup("Tell me about Merlot production in Bordeaux")
        assertNull(answer.refusal)
        assertTrue(answer.context.orEmpty(), answer.context.orEmpty().contains("Cabernet Sauvignon"))
    }
}
