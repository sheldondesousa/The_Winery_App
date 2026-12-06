package com.sheldondesousa.uncork.ui.favorites

import com.sheldondesousa.uncork.model.WinePreferences
import com.sheldondesousa.uncork.model.toGuidedCriteria
import com.sheldondesousa.uncork.ui.conversation.WineSuggestion
import com.sheldondesousa.uncork.ui.conversation.withStandardData
import com.sheldondesousa.uncork.ui.stageshow.toStageWine
import org.json.JSONObject
import org.junit.Assert.*
import org.junit.Test

class StandardWineDataTest {
    @Test fun legacyFavouriteLoadsWithStandardLabelsAndUnknownFacts() {
        val wine = JSONObject("""{"name":"Saved wine","region":"Bordeaux","tannin":"Astringent","body":"","acidity":null,"favoriteRating":4}""").toSuggestion()
        assertEquals("High", wine.tannin)
        assertEquals("Bordeaux", wine.province)
        assertEquals("Unknown", wine.body)
        assertEquals("Unknown", wine.acidity)
        assertEquals(4, wine.favoriteRating)
        assertTrue(wine.isFavorite)
    }
    @Test fun savedDataAndDetailScreenAgreeAndKeepNumericRatings() {
        val original = WineSuggestion("Saved wine", "", tannin = "Very firm", body = "-", rating = 92)
        val saved = original.toJson().toSuggestion()
        assertEquals("High", saved.tannin)
        assertEquals("Unknown", saved.province)
        assertEquals("Unknown", saved.body)
        assertEquals(92, saved.rating)
        assertEquals(saved.tannin, original.toStageWine().ai.tannin)
        assertEquals(saved.province, original.toStageWine().ai.province)
        assertEquals(original.withStandardData(), original.withStandardData().withStandardData())
    }
    @Test fun oldChatPreferencesRemainActiveFilters() {
        val preferences = WinePreferences.fromJsonOrNull("""{"tannin":"Moderate"}""")!!
        assertEquals("Medium", preferences.tannin)
        assertEquals("Medium", preferences.toSelectionCriteria().tannin)
        assertEquals("Medium", WinePreferences(tannin = "Moderate").toGuidedCriteria()!!.tannin)
        assertEquals("Medium", WinePreferences(tannin = "Moderate").toBasisSuggestion().tannin)
    }
}
