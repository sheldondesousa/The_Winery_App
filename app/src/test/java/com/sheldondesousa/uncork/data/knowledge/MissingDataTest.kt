package com.sheldondesousa.uncork.data.knowledge

import com.sheldondesousa.uncork.data.profile.VarietyRegionProfile
import com.sheldondesousa.uncork.data.profile.withUnknownMissingValues
import java.io.File
import org.json.JSONArray
import org.json.JSONObject
import org.junit.Assert.*
import org.junit.Test

class MissingDataTest {
    @Test fun unavailableValuesBecomeUnknownWithoutChangingMeaningfulAbsence() {
        listOf(null, "", "  ", "-", "null", "unknown").forEach { assertEquals("Unknown", MissingData.text(it)) }
        assertEquals("None", MissingData.text("None"))
        assertEquals("Not applicable", MissingData.text("Not applicable"))
        assertEquals(listOf("Unknown"), MissingData.list(emptyList()))
        assertEquals(listOf("cherry"), MissingData.list(listOf("Unknown", "cherry", "")))
    }

    @Test fun newSavedProfilesCannotStoreUnavailableCellsAsNullOrBlank() {
        val profile = VarietyRegionProfile("France", "", "Merlot", null, null, "", emptyList(), "", "", "")
            .withUnknownMissingValues()
        assertEquals("Unknown", profile.province)
        assertEquals("Unknown", profile.body)
        assertEquals("Unknown", profile.tanninOriginal)
        assertEquals("Unknown", profile.cachedWineName)
        assertEquals(listOf("Unknown"), profile.flavorNotes)
    }

    @Test fun bundledKnowledgeHasNoNullOrBlankFactualValues() {
        fun check(value: Any) {
            assertNotEquals(JSONObject.NULL, value)
            when (value) {
                is JSONObject -> value.keys().forEach { check(value.get(it)) }
                is JSONArray -> (0 until value.length()).forEach { check(value.get(it)) }
                is String -> assertTrue("Blank factual string", value.isNotBlank())
            }
        }
        check(JSONArray(File("src/main/assets/grape_profile_kaggle_extracted.json").readText()))
        check(JSONObject(File("src/main/assets/knowledge/french_wine_production.json").readText()))
        File("src/main/assets/knowledge/grape_profile_internal.jsonl").forEachLine { if (it.isNotBlank()) check(JSONObject(it)) }
    }

    @Test fun unknownMarkersAreNotAliasesOrWineries() {
        val grapes = GrapeProfileInternal.fromJsonLines(File("src/main/assets/knowledge/grape_profile_internal.jsonl").readText())
        assertTrue(grapes.findMentioned("Tell me about Unknown").isEmpty())
        val directory = WineriesDirectory.fromCsv("country,region,sub_region,winery\nFrance,Bordeaux,Unknown,Unknown\nFrance,Bordeaux,Unknown,Example Estate")
        assertEquals(1, directory.size)
        assertTrue(directory.subRegions("France", "Bordeaux").isEmpty())
    }
}
