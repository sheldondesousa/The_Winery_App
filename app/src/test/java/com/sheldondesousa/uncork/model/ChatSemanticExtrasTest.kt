package com.sheldondesousa.uncork.model

import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.runBlocking
import org.junit.Assert.*
import org.junit.Test

class ChatSemanticExtrasTest {
    private class Exact(var result: AskLookup) : AskExtras {
        var resets = 0
        override suspend fun forQuestion(query: String) = result.context
        override suspend fun lookup(query: String) = result
        override suspend fun wineryList(query: String) = "existing winery list"
        override fun reset() { resets++ }
    }

    @Test fun existingAnswersAndRefusalsNeverUseSemanticMatching() = runBlocking {
        for (result in listOf(
            AskLookup("exact facts"), AskLookup(null, "Which wine do you mean?"),
            AskLookup(null, ChatFlowText.NO_INFORMATION),
            AskLookup(null, outcome = AskLookupOutcome.ALREADY_IN_CONVERSATION),
        )) {
            val extras = ChatSemanticExtras(Exact(result)) { error("Must not search") }
            assertSame(result, extras.lookup("Something fruity with dinner"))
        }
    }

    @Test fun nativeToolPathReceivesSummaryWithoutRunningOldLookupFirst() = runBlocking {
        val exact = Exact(AskLookup(null, "old refusal"))
        val extras = ChatSemanticExtras(exact, fullSearchEnabled = { true }, toolLookup = { query, summary ->
            assertEquals("Any reviews?", query)
            assertEquals("Cabernet in Bordeaux", summary)
            AskLookup("verified review results")
        }) { error("Legacy search must not execute") }
        assertTrue(extras.usesSearchTool)
        assertEquals("verified review results", extras.lookupWithContext("Any reviews?", "Cabernet in Bordeaux").context)
    }
    @Test fun unsupportedFallbackRouteKeepsExistingDirectoryLookup() = runBlocking {
        val extras = ChatSemanticExtras(Exact(AskLookup(null)), fullSearchEnabled = { false },
            contextRoutingEnabled = { true }, toolLookup = { _, _ -> null }) { error("No broader semantic search") }
        assertEquals("existing winery list", extras.lookupWithContext("List wineries in Bordeaux", null).refusal)
    }
    @Test fun genericQuestionCanReceiveSemanticNotes() = runBlocking {
        var searched = ""
        val extras = ChatSemanticExtras(Exact(AskLookup(null))) { searched = it; "curated notes" }
        val result = extras.lookup("Something crisp with grilled fish")
        assertEquals("Something crisp with grilled fish", searched)
        assertEquals("curated notes", result.context)
        assertEquals(AskLookupOutcome.CONTEXT, result.outcome)
    }

    @Test fun unrelatedOrWeakMatchKeepsExistingResult() = runBlocking {
        val exact = Exact(AskLookup(null))
        assertSame(exact.result, ChatSemanticExtras(exact) { null }.lookup("Hello"))
    }

    @Test fun semanticSearchCannotSupplyLivePricesOrAvailability() = runBlocking {
        val extras = ChatSemanticExtras(Exact(AskLookup(null))) { error("Must not search") }
        for (query in listOf("What is the price?", "Where can I buy wine?", "What is the current rating?")) {
            assertNull(extras.lookup(query).context)
        }
    }

    @Test fun wineryListsAndResetStayWithExistingLookup() = runBlocking {
        val exact = Exact(AskLookup(null))
        val extras = ChatSemanticExtras(exact) { error("Must not search") }
        assertEquals("existing winery list", extras.wineryList("list wineries"))
        extras.reset()
        assertEquals(1, exact.resets)
    }

    @Test fun unavailableEmbeddingEngineFallsBackToExistingLookup() = runBlocking {
        val exact = Exact(AskLookup(null))
        var reported = false
        val extras = ChatSemanticExtras(exact, reportFailure = { reported = true }) { throw IllegalStateException("unavailable") }
        assertSame(exact.result, extras.lookup("Crisp wine with fish"))
        assertTrue(reported)
    }

    @Test fun excludedSourcesKeepTheirExistingLookup() = runBlocking {
        for (result in listOf(AskLookup("existing source facts"), AskLookup(null),
            AskLookup(null, outcome = AskLookupOutcome.ALREADY_IN_CONVERSATION))) {
            val extras = ChatSemanticExtras(Exact(result)) { error("Excluded source must not use embeddings") }
            for (query in listOf("French Chardonnay rated at least 90", "What do critics say?", "List wineries in France")) {
                assertSame(result, extras.lookup(query))
            }
        }
    }

    @Test fun productionQuestionsCanUseTheGroupedNotes() = runBlocking {
        val extras = ChatSemanticExtras(Exact(AskLookup(null))) { "verified production notes" }
        assertEquals("verified production notes", extras.lookup("How is wine fermented?").context)
    }

    @Test fun fullIndexCanSupplementExactContextWithVerifiedReviews() = runBlocking {
        var searched = false
        val extras = ChatSemanticExtras(Exact(AskLookup("general grape facts")), fullSearchEnabled = { true }) {
            searched = true; "verified French Chardonnay reviews rated 90+"
        }
        val result = extras.lookup("French Chardonnay rated at least 90")
        assertTrue(searched)
        assertTrue(result.context!!.contains("general grape facts"))
        assertTrue(result.context.contains("verified French Chardonnay"))
    }

    @Test fun fullIndexNeverRelaxesAnUnmatchedRatingConstraint() = runBlocking {
        val extras = ChatSemanticExtras(Exact(AskLookup("general grape facts")), fullSearchEnabled = { true }) { null }
        val result = extras.lookup("Chardonnay rated above 98")
        assertNull(result.context)
        assertNotNull(result.refusal)
    }

    @Test fun fullIndexStillRespectsExplicitRefusals() = runBlocking {
        val refusal = AskLookup(null, ChatFlowText.NO_INFORMATION)
        val extras = ChatSemanticExtras(Exact(refusal), fullSearchEnabled = { true }) { error("Must not search") }
        assertSame(refusal, extras.lookup("Wine from an unknown region"))
    }

    @Test fun cancellationIsNotTurnedIntoAnAnswer() = runBlocking {
        val extras = ChatSemanticExtras(Exact(AskLookup(null))) { throw CancellationException("stop") }
        try {
            extras.lookup("Crisp wine with fish")
            fail("Expected cancellation")
        } catch (_: CancellationException) { }
    }

    @Test fun rankingRejectsInvalidVectorsAndLimitsEvidence() {
        val query = floatArrayOf(1f, 0f)
        assertEquals(-1.0, ChatSemanticRanking.cosine(query, floatArrayOf(1f)), 0.0)
        assertEquals(-1.0, ChatSemanticRanking.cosine(query, floatArrayOf(Float.NaN, 0f)), 0.0)
        assertEquals(-1.0, ChatSemanticRanking.cosine(query, floatArrayOf(0f, 0f)), 0.0)
        assertEquals(listOf(2, 1), ChatSemanticRanking.select(query, listOf(
            floatArrayOf(0f, 1f), floatArrayOf(0.8f, 0.6f), floatArrayOf(1f, 0f), floatArrayOf(0.7f, 0.7f),
        )))
        assertTrue(ChatSemanticRanking.select(query, listOf(floatArrayOf(-1f, 0f))).isEmpty())
    }
}
