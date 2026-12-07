package com.sheldondesousa.uncork.model

import com.sheldondesousa.uncork.data.chatsearch.ChatSearchFilters
import org.junit.Assert.*
import org.junit.Test

class ChatLocationConfirmationTest {
    private val resolver = ChatSearchScopeResolver(listOf("United States", "France"), listOf("Bordeaux"), emptyList(), listOf("Merlot", "Pinot Gris"), emptyList())
    private val old = ChatSearchFilters(countries = listOf("united states"), grapes = listOf("pinot gris"), sourceType = "regional_profile")
    @Test fun questionIsAppWrittenAndYesResumesOriginalMerlotSearch() {
        val state = ChatLocationConfirmation()
        val confirmation = state.resolve("How is Merlot produced?", old, resolver, emptyList())
        assertEquals("Are you referring to Merlot production in United States?", confirmation.prompt)
        assertNull(confirmation.scope)
        val yes = state.resolve("yes", old, resolver, emptyList())
        assertNull(yes.prompt)
        assertTrue(yes.query.contains("Merlot"))
        assertEquals("production", yes.scope!!.filters.sourceType)
        assertEquals(listOf("merlot"), yes.scope.filters.grapes)
        assertEquals(listOf("united states"), yes.scope.filters.countries)
    }
    @Test fun noAsksForPlaceAndReplacementKeepsOriginalSubject() {
        val state = ChatLocationConfirmation()
        state.resolve("How is Merlot produced?", old, resolver, emptyList())
        val no = state.resolve("no", old, resolver, emptyList())
        assertEquals("Which country or region do you mean?", no.prompt)
        assertTrue(no.forgetLocation)
        val replacement = state.resolve("Bordeaux", old, resolver, emptyList())
        assertNull(replacement.prompt)
        assertEquals(listOf("merlot"), replacement.scope!!.filters.grapes)
        assertEquals(listOf("bordeaux"), replacement.scope.filters.provinces)
        assertTrue(replacement.scope.filters.countries.isEmpty())
    }
    @Test fun directCorrectionAndExplicitLocationDoNotNeedAnotherConfirmation() {
        val state = ChatLocationConfirmation()
        state.resolve("How is Merlot produced?", old, resolver, emptyList())
        assertEquals(listOf("france"), state.resolve("No, France", old, resolver, emptyList()).scope!!.filters.countries)
        assertNull(state.resolve("How is Merlot produced in France?", old, resolver, emptyList()).prompt)
    }
    @Test fun negativePlacePhraseIsNotMistakenForAcceptingThatPlace() {
        assertNull(resolver.explicitPlace("not USA"))
        assertEquals(listOf("united states"), resolver.explicitPlace("USA")!!.countries)
    }
    @Test fun resetForgetsPendingConfirmationAndNormalFollowUpsKeepTheirScope() {
        val state = ChatLocationConfirmation()
        state.resolve("How is Merlot produced?", old, resolver, emptyList())
        state.clear()
        assertNull(state.resolve("yes", ChatSearchFilters(), resolver, emptyList()).prompt)
        assertNull(state.resolve("Any reviews?", old, resolver, emptyList()).prompt)
    }
}
