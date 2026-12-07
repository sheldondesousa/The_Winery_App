package com.sheldondesousa.uncork.model

import com.sheldondesousa.uncork.data.chatsearch.ChatSearchFilters
import org.junit.Assert.*
import org.junit.Test

class ChatSearchToolTest {
    private val resolver = ChatSearchScopeResolver(listOf("France", "United States"), listOf("Bordeaux", "California"), emptyList(), listOf("Cabernet Sauvignon", "Merlot"), listOf("Château Example"))

    @Test fun reviewFollowUpKeepsGrapePlaceAndVerifiedWineries() {
        val first = resolver.resolve("Cabernet Sauvignon wineries in Bordeaux", ChatSearchFilters(), emptyList())
        assertEquals("wine_review", first.filters.sourceType)
        val next = resolver.resolve("Any reviews?", first.filters, listOf("Château Example"))
        assertTrue(next.filters.grapes.contains("cabernet sauvignon"))
        assertFalse(next.filters.grapes.contains("sauvignon blanc"))
        assertEquals(listOf("bordeaux"), next.filters.provinces)
        assertEquals(listOf("Château Example"), next.filters.wineries)
        assertEquals("wine_review", next.filters.sourceType)
        val request = ChatSearchRequest("Reviews of Cabernet Sauvignon from Bordeaux", "wine_review")
        assertEquals(next.filters, next.validate(request)) // Missing model arguments cannot remove grounded filters.
    }
    @Test fun explicitNewLocationDropsOldWineryRestriction() {
        val old = ChatSearchFilters(provinces = listOf("bordeaux"), grapes = listOf("merlot"), sourceType = "wine_review")
        val next = resolver.resolve("Any reviews from California?", old, listOf("Château Example"))
        assertEquals(listOf("california"), next.filters.provinces)
        assertTrue(next.filters.wineries.isEmpty())
        assertEquals(listOf("merlot"), next.filters.grapes)
    }
    @Test fun inventedLocationOrWineryIsRejected() {
        val scope = ChatSearchScope(ChatSearchFilters(provinces = listOf("bordeaux"), sourceType = "wine_review"))
        for (request in listOf(
            ChatSearchRequest("reviews", "wine_review", region = "California"),
            ChatSearchRequest("reviews", "wine_review", wineries = listOf("Invented Winery")),
            ChatSearchRequest("reviews", "winery"),
        )) {
            assertThrows(IllegalArgumentException::class.java) { scope.validate(request) }
        }
    }
    @Test fun newMerlotProductionQuestionDoesNotInheritUsaFromPinotDiscussion() {
        val old = ChatSearchFilters(countries = listOf("united states"), grapes = listOf("pinot gris"), sourceType = "regional_profile")
        val next = resolver.resolve("how is Merlot produced.", old, emptyList())
        assertEquals("production", next.filters.sourceType)
        assertEquals(listOf("merlot"), next.filters.grapes)
        assertTrue(next.filters.countries.isEmpty())
        assertTrue(next.filters.provinces.isEmpty())
    }
    @Test fun explicitFollowUpRetainsLocationForNewGrape() {
        val old = ChatSearchFilters(countries = listOf("france"), provinces = listOf("bordeaux"), grapes = listOf("cabernet sauvignon"), sourceType = "production")
        val next = resolver.resolve("And Merlot?", old, emptyList())
        assertEquals("production", next.filters.sourceType)
        assertEquals(listOf("bordeaux"), next.filters.provinces)
        assertEquals(listOf("merlot"), next.filters.grapes)
        val explicit = resolver.resolve("How is Merlot produced in USA?", old, emptyList())
        assertEquals(listOf("united states"), explicit.filters.countries)
    }
    @Test fun wineryArgumentsAreBoundSqlValues() {
        val name = "Château O'Example"
        val (sql, args) = ChatSearchFilters(wineries = listOf(name), sourceType = "wine_review").sql()
        assertTrue(sql.contains("winery IN (?)"))
        assertFalse(sql.contains(name))
        assertTrue(args.contains(name))
    }
    @Test fun emptyOptionalFieldsMayBeOmittedWithoutLosingGroundedFilters() {
        val request = ChatSearchTool.parse(mapOf("query" to "Merlot", "source_type" to "grape_profile"))
        assertTrue(request.wineries.isEmpty())
        assertEquals("Merlot", request.query)
    }
    @Test fun referenceWordIsNotAnExplicitWineryName() {
        val withThere = ChatSearchScopeResolver(listOf("France"), listOf("Bordeaux"), emptyList(), listOf("Merlot"), listOf("There"))
        val scope = withThere.resolve("name 10 wineries from there?", ChatSearchFilters(grapes = listOf("merlot"), sourceType = "production"), emptyList())
        assertTrue(scope.filters.wineries.isEmpty())
        assertEquals(listOf("There"), withThere.resolve("the winery called There", ChatSearchFilters(), emptyList()).filters.wineries)
        val call = ChatSearchTool.parse(mapOf("source_type" to "wine_review", "query" to "Merlot wineries in Bordeaux", "region" to listOf("Bordeaux")))
        val filtered = scope.validate(call, listOf(ChatReferenceLocation("France", "Bordeaux", "")))
        assertEquals(listOf("bordeaux"), filtered.provinces)
        assertTrue(filtered.wineries.isEmpty())
    }
    @Test fun multipleRegionsAndUngroundedReferenceLocationsAreRejected() {
        assertThrows(IllegalArgumentException::class.java) {
            ChatSearchTool.parse(mapOf("source_type" to "winery", "region" to listOf("Bordeaux", "California")))
        }
        val scope = ChatSearchScope(ChatSearchFilters(sourceType = "winery"))
        assertThrows(IllegalArgumentException::class.java) {
            scope.validate(ChatSearchRequest("wineries", "winery", region = "California"), listOf(ChatReferenceLocation("France", "Bordeaux", "")))
        }
    }
    @Test fun malformedToolArgumentsAreRejected() {
        assertThrows(IllegalArgumentException::class.java) { ChatSearchTool.parse(mapOf("query" to "reviews")) }
    }
}
