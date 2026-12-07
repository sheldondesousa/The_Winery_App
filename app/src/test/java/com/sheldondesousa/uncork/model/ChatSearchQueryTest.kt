package com.sheldondesousa.uncork.model

import org.junit.Assert.*
import org.junit.Test

class ChatSearchQueryTest {
    @Test fun extractsExactLocationGrapeAndRatingAlongsideSemanticWords() {
        val result = ChatSearchQuery.parse("A crisp French Chardonnay from Chablis rated at least 90",
            listOf("France", "Italy"), listOf("Burgundy"), listOf("Chablis"), listOf("Chardonnay"))
        assertEquals(listOf("france"), result.countries)
        assertEquals(listOf("chablis"), result.subRegions)
        assertTrue(result.grapes.contains("chardonnay"))
        assertEquals(90, result.minRating)
        assertNull(result.maxRating)
        assertEquals("wine_review", result.sourceType)
    }
    @Test fun generalKnowledgeDoesNotScanIndividualReviewsOrWineries() {
        val general = ChatSearchQuery.parse("tell me something about wine?", emptyList(), emptyList(), emptyList(), emptyList())
        assertEquals("grape_profile", general.sourceType)
        val regional = ChatSearchQuery.parse("Tell me about Bordeaux wines", listOf("France"), listOf("Bordeaux"), emptyList(), emptyList())
        assertEquals("regional_profile", regional.sourceType)
        assertEquals(listOf("bordeaux"), regional.provinces)
    }
    @Test fun numericalLimitsAreNotSemanticApproximations() {
        assertEquals(90 to null, ChatSearchQuery.ratings("90+ points"))
        assertEquals(91 to null, ChatSearchQuery.ratings("rated above 90"))
        assertEquals(null to 89, ChatSearchQuery.ratings("rated under 90"))
        assertEquals(92 to 92, ChatSearchQuery.ratings("rated 92"))
        assertEquals(90 to 95, ChatSearchQuery.ratings("at least 90 and at most 95 points"))
        assertEquals(90 to 95, ChatSearchQuery.ratings("between 90 and 95 points"))
        assertEquals(90 to 95, ChatSearchQuery.ratings("rated 90–95"))
        assertEquals(90 to null, ChatSearchQuery.ratings("90 points or higher"))
        assertEquals(null to 95, ChatSearchQuery.ratings("95 points or less"))
        assertEquals(null to null, ChatSearchQuery.ratings("A 2019 Chardonnay"))
    }
    @Test fun longestLocationWinsWithoutMatchingInsideWords() {
        val result = ChatSearchQuery.parse("Wine from South Africa and New South Wales",
            listOf("South Africa", "Africa"), listOf("New South Wales", "Wales"), emptyList(), emptyList())
        assertTrue(result.countries.contains("south africa"))
        assertFalse(result.countries.contains("africa"))
        assertEquals(listOf("new south wales"), result.provinces)
        assertTrue(ChatSearchQuery.parse("Frenchman", emptyList(), emptyList(), emptyList(), emptyList()).countries.isEmpty())
    }
    @Test fun evidenceTypeMatchesTheQuestion() {
        fun type(query: String) = ChatSearchQuery.parse(query, emptyList(), emptyList(), emptyList(), emptyList()).sourceType
        assertEquals("wine_review", type("What do critics say?"))
        assertEquals("production", type("How is wine fermented?"))
        assertEquals("winery", type("List wineries in France"))
    }

    @Test fun provinceNamesDoNotInventAnotherCountryFilter() {
        for (province in listOf("British Columbia", "New Mexico")) {
            val result = ChatSearchQuery.parse("wine from $province", listOf("United Kingdom", "Mexico", "Canada", "United States"),
                listOf("British Columbia", "New Mexico"), emptyList(), emptyList())
            assertTrue(result.countries.isEmpty())
            assertEquals(listOf(province.chatNormalized()), result.provinces)
        }
    }

    @Test fun knownGrapeAliasesMatchTheirActualDatabaseSpellings() {
        val result = ChatSearchQuery.parse("Shiraz from Australia", listOf("Australia"), emptyList(), emptyList(), listOf("Syrah", "Shiraz"))
        assertTrue(result.grapes.containsAll(listOf("syrah", "shiraz")))
    }
}
