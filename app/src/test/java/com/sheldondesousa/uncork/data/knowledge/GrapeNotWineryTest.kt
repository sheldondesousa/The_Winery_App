package com.sheldondesousa.uncork.data.knowledge

import com.sheldondesousa.uncork.model.WineAskExtras
import java.io.File
import kotlinx.coroutines.runBlocking
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

/** A grape named in a question is not a winery that happens to share its name (Weingut Kerner, Château Carignan). */
class GrapeNotWineryTest {
    private val internal = GrapeProfileInternal.fromJsonLines(File("src/main/assets/knowledge/grape_profile_internal.jsonl").readText())
    private val directory = WineriesDirectory.fromCsv(File("src/main/assets/knowledge/wineries_directory.csv").readText())

    private fun extras(variety: String) =
        WineAskExtras(internal, ownVariety = listOf(variety), loadWineries = { directory }, loadReviews = { _, _ -> null })

    @Test fun aGrapeQuestionIsNotAnsweredWithAWinery() = runBlocking {
        listOf(
            "Kerner" to "How lively is the acidity in Kerner?",
            "Kerner" to "Can you confirm Kerner has firm tannins?",
            "Müller-Thurgau" to "What country is Müller-Thurgau from?",
            "Müller-Thurgau" to "Describe the character of Müller-Thurgau briefly.",
            "Carignan" to "What is the birthplace of Carignan?",
        ).forEach { (grape, question) ->
            val lookup = extras(grape).lookup(question)
            assertEquals(question, null, lookup.refusal)
            assertFalse("$question: ${lookup.context}", lookup.context.orEmpty().contains("entries for wineries"))
        }
    }

    @Test fun aShortWineryNameNeedsAWineryWord() = runBlocking {
        val without = extras("Merlot").lookup("Tell me about Ausone.")
        assertFalse(without.refusal.orEmpty() + without.context.orEmpty(), (without.refusal.orEmpty() + without.context.orEmpty()).contains("Ausone is in"))
        val with = extras("Merlot").lookup("Which winery is Ausone?")
        assertTrue(with.refusal.orEmpty() + with.context.orEmpty(), (with.refusal.orEmpty() + with.context.orEmpty()).contains("Ausone"))
    }

    @Test fun aWineryNamedInFullIsStillFound() = runBlocking {
        val text = extras("Kerner").lookup("Where is Weingut Kerner?")
        assertTrue(text.refusal.orEmpty() + text.context.orEmpty(), (text.refusal.orEmpty() + text.context.orEmpty()).contains("Weingut Kerner"))
        assertTrue(extras("Merlot").lookup("Tell me about Château Carignan.").let { (it.refusal.orEmpty() + it.context.orEmpty()).contains("Carignan") })
    }
}
