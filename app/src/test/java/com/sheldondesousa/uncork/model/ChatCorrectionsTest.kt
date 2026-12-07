package com.sheldondesousa.uncork.model

import com.sheldondesousa.uncork.ui.conversation.*
import org.junit.Assert.*
import org.junit.Test

class ChatCorrectionsTest {
    private val matcher = ChatSpellingMatcher(mapOf("region" to listOf("Rioja","Rueda","Bordeaux"), "country" to listOf("France","Spain"), "grape" to listOf("Merlot","Chardonnay")))
    @Test fun typoIsConfirmedBeforeCorrectedSearch() {
        val state=ChatCorrectionState()
        val first=state.prepare("tell me about roija",matcher::suggest,matcher::replaceSubject)
        assertEquals("Did you mean Rioja?",first.prompt)
        val yes=state.prepare("yes",matcher::suggest,matcher::replaceSubject)
        assertNull(yes.prompt)
        assertEquals("tell me about Rioja",yes.question)
        assertEquals("tell me about roija",yes.replaceOriginal)
        assertTrue(yes.resetContext)
    }
    @Test fun explicitCorrectionReplacesPreviousQuestionWithoutInventingNewIntent() {
        val state=ChatCorrectionState();state.completed("tell me about roija")
        val result=state.prepare("I meant Rioja",matcher::suggest,matcher::replaceSubject)
        assertEquals("tell me about Rioja",result.question)
        assertEquals("tell me about roija",result.discardSummary)
        assertNull(result.prompt)
    }
    @Test fun noRequiresUserSpellingAndDoesNotAcceptSuggestedName() {
        val state=ChatCorrectionState();state.prepare("tell me about roija",matcher::suggest,matcher::replaceSubject)
        assertEquals("Please enter the correct spelling.",state.prepare("no",matcher::suggest,matcher::replaceSubject).prompt)
        val replacement=state.prepare("Rueda",matcher::suggest,matcher::replaceSubject)
        assertEquals("tell me about Rueda",replacement.question)
        assertEquals("tell me about roija",replacement.replaceOriginal)
    }
    @Test fun knownNamesAndOrdinaryQuestionWordsAreNotCorrected() {
        assertNull(matcher.suggest("Tell me about Rioja"))
        assertNull(matcher.suggest("What is the origin of Merlot?"))
        assertEquals("Chardonnay",matcher.suggest("Tell me about Chardonay")!!.replacement)
    }
    @Test fun rewriteMustRetainExplicitEntityAndQuestionType() {
        assertFalse(matcher.safeRewrite("Tell me about Rioja", "What is the history of wine production in Rueda?"))
        assertFalse(matcher.safeRewrite("Tell me about Rioja", "What is the production history of Rioja?"))
        assertFalse(matcher.safeRewrite("Tell me about Rioja", "Tell me about Merlot in Rioja"))
        assertTrue(matcher.safeRewrite("Tell me about Rioja", "What can you tell me about Rioja?"))
        assertTrue(matcher.safeRewrite("Any wineries in the region?", "What wineries exist in Bordeaux?"))
    }
    @Test fun correctionRemovesSupersededTurnFromVisibleHistory() {
        val messages=mutableListOf(ChatMessage(1,MessageAuthor.User,"Earlier question"),ChatMessage(2,MessageAuthor.Assistant,"Earlier answer"),
            ChatMessage(3,MessageAuthor.User,"tell me about roija"),ChatMessage(4,MessageAuthor.Assistant,"Did you mean Rioja?"),ChatMessage(5,MessageAuthor.User,"Yes"))
        messages.applyQuestionCorrection("tell me about roija","tell me about Rioja")
        assertEquals(3,messages.size)
        assertEquals("tell me about Rioja",messages.last().text)
        assertFalse(messages.any { it.text.contains("roija") || it.text=="Yes" })
    }
    @Test fun correctionDropsBadAnswerFromSummaryAndResetDropsPendingSuggestion() {
        val summary=ChatConversationSummary();summary.record("Merlot", "Earlier good answer")
        summary.record("tell me about roija", "Wrong Rueda answer")
        summary.discardCorrectedTurn("tell me about roija")
        assertFalse(summary.text()!!.contains("Rueda"))
        assertFalse(summary.text()!!.contains("roija"))
        val state=ChatCorrectionState();state.prepare("roija",matcher::suggest,matcher::replaceSubject);state.clear()
        assertNull(state.prepare("yes",matcher::suggest,matcher::replaceSubject).replaceOriginal)
    }
}
