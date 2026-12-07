package com.sheldondesousa.uncork.model

import org.junit.Assert.*
import org.junit.Test

/** Algorithm checks only: no labelled question dataset, model scoring benchmark or routing eval. */
class QueryRouterTest {
    @Test fun clearWinnerIsTheOnlySelectedSource() {
        val route = QueryRouter.decide(mapOf("production" to .82, "wine_review" to .55))
        assertEquals(setOf("production"), route.sources)
        assertEquals(RouteConfidence.CLEAR, route.confidence)
    }
    @Test fun closeScoresSelectBothAndRetainAllScores() {
        val scores = mapOf("production" to .74, "wine_review" to .72, "winery" to .50)
        val route = QueryRouter.decide(scores)
        assertEquals(setOf("production", "wine_review"), route.sources)
        assertEquals(scores, route.scores)
        assertEquals(RouteConfidence.CLOSE, route.confidence)
    }
    @Test fun weakOrUncertainScoresRequireClarification() {
        for (scores in listOf(mapOf("a" to .3, "b" to .29), mapOf("a" to .60, "b" to .40))) {
            val route = QueryRouter.decide(scores)
            assertTrue(route.sources.isEmpty())
            assertEquals(RouteConfidence.NEEDS_CLARIFICATION, route.confidence)
        }
    }
    @Test fun sourceScoreIsMeanOfTopThreeNotItsSingleBestExample() {
        val vectors = linkedMapOf("production" to listOf(floatArrayOf(1f,0f),floatArrayOf(0f,1f),floatArrayOf(0f,1f),floatArrayOf(-1f,0f)))
        repeat(4) { vectors["other$it"] = List(3) { floatArrayOf(.7f,.7f) } }
        val route = QueryRouter(vectors).route(floatArrayOf(1f,0f))
        assertEquals(1.0/3.0, route.scores.getValue("production"), .00001)
    }
    @Test fun followUpsNeedRewriteButFullySpecifiedLongQuestionsDoNot() {
        assertTrue(QueryRouter.needsRewrite("Any wineries in the region?"))
        assertTrue(QueryRouter.needsRewrite("Where is it from?"))
        assertTrue(QueryRouter.needsRewrite("Any reviews?"))
        assertFalse(QueryRouter.needsRewrite("Explain the fermentation process for Merlot in Bordeaux"))
    }
}
