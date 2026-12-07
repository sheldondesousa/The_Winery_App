package com.sheldondesousa.uncork.model

import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

class OpenBottleReferenceTest {
    @Test
    fun theUsersOwnWordsForTheOpenBottleAreSpotted() {
        listOf(
            "What about this bottle?", "Is the bottle I selected dry?", "Tell me about the bottle I picked", "How is the current bottle made?",
        ).forEach { assertTrue(it, WineFactsNote.refersToOpenBottle(it)) }
    }

    @Test
    fun theBottleNameCountsOnlyWhenItIsKnown() {
        assertTrue(WineFactsNote.refersToOpenBottle("Is Château Margaux sweet?", "Château Margaux"))
        assertFalse(WineFactsNote.refersToOpenBottle("Is Château Margaux sweet?", "Unknown"))
        assertFalse(WineFactsNote.refersToOpenBottle("Is Château Margaux sweet?", ""))
    }

    @Test
    fun otherQuestionsAreNotSpotted() {
        listOf("Thanks!", "What is the tannin?", "Tell me about it", "Which wineries are in Napa?", "What about this wine?")
            .forEach { assertFalse(it, WineFactsNote.refersToOpenBottle(it, "Château Margaux")) }
    }
}
