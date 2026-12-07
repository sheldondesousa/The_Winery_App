package com.sheldondesousa.uncork.model

import com.sheldondesousa.uncork.data.chatsearch.ChatSearchFilters
import org.junit.Assert.*
import org.junit.Test

class ChatEntityExtractionTest {
    @Test fun modelSelectsWineryIntentAndBordeauxFromProductionContext() {
        val context = ChatSearchFilters(grapes = listOf("merlot"), sourceType = "production")
        val request = ChatSearchRequest("Merlot wineries in Bordeaux", "", region = "Bordeaux", grapes = listOf("Merlot"), intent = "wineries")
        val actual = ChatEntityExtraction.validate(request, ChatSearchFilters(), context, context,
            listOf(ChatReferenceLocation("France", "Bordeaux", "")))
        assertEquals("wine_review", actual.sourceType)
        assertEquals(listOf("merlot"), actual.grapes)
        assertEquals(listOf("bordeaux"), actual.provinces)
    }
    @Test fun modelCanLeaveUnrelatedOldLocationOutOfNewSubject() {
        val current = ChatSearchFilters(grapes = listOf("merlot"))
        val previous = ChatSearchFilters(countries = listOf("united states"), grapes = listOf("pinot gris"))
        val request = ChatSearchRequest("Merlot production", "", grapes = listOf("Merlot"), intent = "production")
        val result = ChatEntityExtraction.validate(request, current, current, previous, emptyList())
        assertTrue(result.countries.isEmpty())
        assertEquals("production", result.sourceType)
    }
    @Test fun explicitCurrentEntitiesCannotBeReplacedWithUnrelatedPreviousEntities() {
        val current = ChatSearchFilters(provinces = listOf("bordeaux"))
        assertThrows(IllegalArgumentException::class.java) {
            ChatEntityExtraction.validate(ChatSearchRequest("wineries", "", region = "California", intent = "wineries"),
                current, current, ChatSearchFilters(provinces = listOf("california")), emptyList())
        }
    }
    @Test fun missingFollowUpEntitiesAreNotSilentlyFilledByTheApp() {
        assertThrows(IllegalStateException::class.java) {
            ChatEntityExtraction.validate(ChatSearchRequest("Any reviews", "", intent = "reviews"), ChatSearchFilters(),
                ChatSearchFilters(grapes = listOf("merlot")), ChatSearchFilters(), emptyList())
        }
    }
    @Test fun nativeCallCarriesIntentAndEntitiesWithoutSourceType() {
        val request = ChatSearchTool.parse(mapOf("intent" to "wineries", "grapes" to listOf("Merlot"), "region" to listOf("Bordeaux")))
        assertEquals("wineries", request.intent)
        assertEquals("Bordeaux", request.region)
        assertEquals("", request.sourceType)
    }
    @Test fun contextualCountryAndRegionCannotComeFromDifferentPlaces() {
        assertThrows(IllegalArgumentException::class.java) {
            ChatEntityExtraction.validate(ChatSearchRequest("wineries there", "", country = "United States", region = "Bordeaux", intent = "wineries"),
                ChatSearchFilters(), ChatSearchFilters(), ChatSearchFilters(countries = listOf("united states")),
                listOf(ChatReferenceLocation("France", "Bordeaux", "")))
        }
    }
}
