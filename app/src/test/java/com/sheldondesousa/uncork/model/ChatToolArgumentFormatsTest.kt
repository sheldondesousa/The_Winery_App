package com.sheldondesousa.uncork.model

import org.json.JSONObject
import org.junit.Assert.*
import org.junit.Test

class ChatToolArgumentFormatsTest {
    @Test fun emptyWineryArgumentsHaveEquivalentRepresentations() {
        for (empty in listOf(null, "", "   ", emptyList<String>(), listOf(""))) {
            val request = ChatSearchTool.parse(mapOf("intent" to "wineries", "wineries" to empty))
            assertTrue(request.wineries.isEmpty())
        }
    }
    @Test fun singleNameCanBeAStringButInvalidTypesAreRejected() {
        assertEquals(listOf("Château Example"), ChatSearchTool.parse(mapOf("intent" to "wineries", "wineries" to "Château Example")).wineries)
        assertThrows(IllegalStateException::class.java) { ChatSearchTool.parse(mapOf("intent" to "wineries", "wineries" to 123)) }
    }
    @Test fun merlotOriginIsAReferenceChoiceFromVerifiedStructuredData() {
        val row = JSONObject().put("origin_country", "France").put("origin_region", "Bordeaux").put("summary", "California")
        val location = ChatReferenceLocation.fromVerifiedRecord("grape_profile", row, null, null, null)
        assertEquals(ChatReferenceLocation("France", "Bordeaux", ""), location)
        assertNull(ChatReferenceLocation.fromVerifiedRecord("grape_profile", JSONObject().put("summary", "Bordeaux"), null, null, null))
    }
}
