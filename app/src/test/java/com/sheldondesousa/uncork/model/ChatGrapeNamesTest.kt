package com.sheldondesousa.uncork.model

import org.junit.Assert.*
import org.junit.Test

class ChatGrapeNamesTest {
    @Test fun knownPluralNamesBecomeSearchableWithoutChangingOtherWords() {
        assertEquals("Merlot and Chardonnay", ChatGrapeNames.canonicalQuestion("Merlots and Chardonnays"))
        assertEquals("Pinot Noir", ChatGrapeNames.canonicalQuestion("Pinot Noirs"))
        assertEquals("merlotsomething Pinot Gris unknowns", ChatGrapeNames.canonicalQuestion("merlotsomething Pinot Gris unknowns"))
    }
    @Test fun summaryRemembersPluralGrapeName() {
        val summary = ChatConversationSummary()
        summary.record("I'm interested in Merlots", "Reply")
        assertTrue(summary.text()!!.contains("Last grape named by user: Merlot"))
    }
}
