package com.sheldondesousa.uncork.data.chatsearch

import org.json.JSONObject
import org.junit.Assert.*
import org.junit.Test

class ChatSourceFingerprintTest {
    @Test fun agreesWithOfflinePythonBuilderIncludingUnicodeAndNulls() {
        val row = JSONObject("""{"é":"Chablis 🍷","number":92,"float":0.93,"missing":null,"nested":[true,"<x/>",{"b":2,"a":"value"}]}""")
        assertEquals("0a12aee5cb94ee5d62a349799bab284890402ec2aac4d1e507861a5fba9ea42f", ChatSourceFingerprint.of(row))
    }
    @Test fun changedRatingOrReviewInvalidatesRecordButObjectKeyOrderDoesNot() {
        val first = JSONObject("""{"points":92,"review_summary":"Crisp","country":"France"}""")
        val reordered = JSONObject("""{"country":"France","review_summary":"Crisp","points":92}""")
        assertEquals(ChatSourceFingerprint.of(first), ChatSourceFingerprint.of(reordered))
        reordered.put("points", 89)
        assertNotEquals(ChatSourceFingerprint.of(first), ChatSourceFingerprint.of(reordered))
        reordered.put("points", 92).put("review_summary", "Soft")
        assertNotEquals(ChatSourceFingerprint.of(first), ChatSourceFingerprint.of(reordered))
    }
    @Test fun vectorStorageRoundTripsAndRejectsCorruption() {
        val vector = FloatArray(768) { (it + 1) / 768f }
        assertArrayEquals(vector, ChatVectorCodec.decode(ChatVectorCodec.encode(vector)), 0f)
        assertNull(ChatVectorCodec.decode(ByteArray(4)))
        assertNull(ChatVectorCodec.decode(ByteArray(3072)))
        val broken = ChatVectorCodec.encode(vector).apply { for (i in 0..3) this[i] = 0xff.toByte() }
        assertNull(ChatVectorCodec.decode(broken))
    }
    @Test fun metadataFiltersStayParameterizedAndRejectMissingRatings() {
        val (sql, args) = ChatSearchFilters(countries = listOf("france"), subRegions = listOf("chablis"), minRating = 90).sql()
        assertTrue(sql.contains("country_key IN (?)"))
        assertTrue(sql.contains("sub_region_key IN (?)"))
        assertTrue(sql.contains("rating >= ?"))
        assertArrayEquals(arrayOf("france", "chablis", "90"), args)
        assertFalse(sql.contains("france"))
    }
}
