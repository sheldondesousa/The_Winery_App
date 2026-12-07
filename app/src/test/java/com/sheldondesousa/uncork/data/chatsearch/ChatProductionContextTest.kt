package com.sheldondesousa.uncork.data.chatsearch

import com.sheldondesousa.uncork.data.knowledge.WineProduction
import org.json.JSONObject
import java.io.File
import org.junit.Assert.*
import org.junit.Test

class ChatProductionContextTest {
    private val root = JSONObject(File("src/main/assets/knowledge/french_wine_production.json").readText())
    private val production = WineProduction.fromJson(root.toString())
    private fun source(grape: String, place: String): JSONObject {
        val grapes = root.getJSONArray("grapes")
        val row = (0 until grapes.length()).map { grapes.getJSONObject(it) }.first { it.getString("name") == grape }
        val records = row.getJSONArray("records")
        return JSONObject().put("country", "France").put("grape", grape)
            .put("record", (0 until records.length()).map { records.getJSONObject(it) }.first { it.getString("place") == place })
    }
    @Test fun bordeauxHitIncludesFrenchProductionStepsWithRegionalOverrides() {
        val original = source("Merlot", "Bordeaux")
        val fingerprint = ChatSourceFingerprint.of(original)
        val result = ChatProductionContext.enrich(production, original)
        val facts = result.getJSONObject("record").getJSONObject("facts")
        assertTrue(facts.has("fermentation"))
        assertTrue(facts.has("harvest"))
        assertEquals("France", facts.getJSONObject("fermentation").getString("from_place"))
        assertTrue(facts.getJSONObject("fermentation").getBoolean("inherited"))
        assertEquals("Bordeaux", facts.getJSONObject("blending").getString("from_place"))
        assertFalse(facts.getJSONObject("blending").getBoolean("inherited"))
        assertEquals(2, result.getJSONArray("supporting_record_ids").length())
        assertEquals(fingerprint, ChatSourceFingerprint.of(original))
        assertFalse(original.getJSONObject("record").getJSONObject("facts").has("fermentation"))
    }
    @Test fun countryRecordDoesNotReceiveChildRegionFacts() {
        val facts = ChatProductionContext.enrich(production, source("Merlot", "France")).getJSONObject("record").getJSONObject("facts")
        assertTrue(facts.has("fermentation"))
        assertFalse(facts.has("grape_role"))
    }
    @Test fun chardonnayInheritsOnlyItsOwnRecordedSteps() {
        val facts = ChatProductionContext.enrich(production, source("Chardonnay", "Burgundy")).getJSONObject("record").getJSONObject("facts")
        assertTrue(facts.has("lees"))
        assertFalse(facts.has("maceration"))
    }
}
