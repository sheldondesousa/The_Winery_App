package com.sheldondesousa.uncork.data.knowledge

import com.sheldondesousa.uncork.model.WineAskExtras
import java.io.File
import kotlinx.coroutines.runBlocking
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

/** A grape named in full (Malvasia Nera) must not borrow the notes of a shorter grape (Malvasia) that is only part of its name. */
class LongerGrapeNameTest {
    private val internal = GrapeProfileInternal.fromJsonLines(File("src/main/assets/knowledge/grape_profile_internal.jsonl").readText())

    private fun extras(variety: String, country: String) =
        WineAskExtras(internal, ownVariety = listOf(variety), ownCountry = country, loadReviews = { _, _ -> null })

    @Test fun aLongerGrapeNameDoesNotFallBackToItsFirstWord() = runBlocking {
        listOf(
            "Malvasia Nera" to "Malvasia (white)",
            "Blauer Portugieser" to "Portugieser (red)",
            "Malvasia Bianca" to "Malvasia (white)",
            "Tempranillo Blanco" to "Tempranillo (red)",
            "Sauvignon Gris" to "Sauvignon Blanc (white)",
            "Malvasia Istriana" to "Malvasia (white)",
        ).forEach { (grape, wrongBlock) ->
            val text = extras(grape, "Luxembourg").forQuestion("What is $grape like?").orEmpty()
            assertFalse("$grape borrowed $wrongBlock: $text", text.contains(wrongBlock))
            assertTrue("$grape: $text", text.contains("No notes were found for $grape in Luxembourg"))
        }
    }

    @Test fun aSlashedNameDoesNotBorrowAShorterGrape() {
        assertEquals(emptyList<String>(), internal.findMentioned("What flavour notes can I expect from Turbiana / Trebbiano di Lugana?").map { it.grape })
    }

    @Test fun theShorterGrapeStillFindsItsOwnNotes() {
        assertEquals(listOf("Malvasia"), internal.findMentioned("How tannic is Malvasia?").map { it.grape })
        assertEquals(listOf("Tempranillo"), internal.findMentioned("What is Tempranillo like?").map { it.grape })
        assertEquals(listOf("Portugieser"), internal.findMentioned("What is Portugieser like?").map { it.grape })
    }
}
