package com.sheldondesousa.uncork.model

import org.junit.Assert.*
import org.junit.Test

class ChatHandbackTest {
    @Test fun knowledgeQuestionsTakePriorityOverPreferenceWords() {
        for (query in listOf("What is red wine", "How is Merlot made in France?", "Tell me about Burgundy", "What is tannin", "do you know wineries in Bordeaux")) {
            assertTrue(query, isOpenDiscussionQuestion(query))
            assertTrue(query, isLikelyDigression(query))
        }
    }
    @Test fun preferenceAnswersRemainInFind() {
        for (query in listOf("red", "France", "I want a red wine", "medium body", "no preference", "res")) {
            assertFalse(query, isOpenDiscussionQuestion(query))
        }
    }
    @Test fun explicitReturnToChatIsRecognised() {
        for (query in listOf("Continue Conversation", "back to chat", "switch to chat", "stop finding wine")) {
            assertTrue(query, requestsContinueConversation(query))
        }
    }
}
