package com.sheldondesousa.uncork.data.knowledge

import com.sheldondesousa.uncork.model.WineAskExtras
import java.io.File
import kotlinx.coroutines.runBlocking
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

/** Words for keeping a wine (cellaring, storing, best after) are tied to the Ageing field, and the grape's own value is quoted. */
class AgeingWordsTest {
    private val internal = GrapeProfileInternal.fromJsonLines(File("src/main/assets/knowledge/grape_profile_internal.jsonl").readText())

    private fun extras(grape: String) =
        WineAskExtras(internal, ownGrapes = internal.find(grape).grapes.map { it.grape }.toSet(), ownVariety = listOf(grape), loadReviews = { _, _ -> null })

    @Test fun anAgeingWordPointsToTheAgeingFieldAndQuotesIt() = runBlocking {
        listOf(
            "What do you say about cellaring Aligoté?" to "Best enjoyed in the first 1–3 years",
            "How long can I store Aligoté?" to "Best enjoyed in the first 1–3 years",
            "Is Aligoté best after a few years?" to "Best enjoyed in the first 1–3 years",
            "Should I keep Aligoté for a few years?" to "Best enjoyed in the first 1–3 years",
            "How well does Aligoté age?" to "Best enjoyed in the first 1–3 years",
        ).forEach { (question, value) ->
            val context = extras("Aligoté").lookup(question).context.orEmpty()
            assertTrue("$question: $context", context.contains("AGEING") && context.contains("Ageing field") && context.contains(value))
        }
    }

    @Test fun otherQuestionsGetNoAgeingHint() = runBlocking {
        listOf("Tell me about Aligoté.", "What is the acidity of Aligoté?", "Where was Aligoté first grown?").forEach {
            assertFalse(it, extras("Aligoté").lookup(it).context.orEmpty().contains("AGEING"))
        }
    }
}
