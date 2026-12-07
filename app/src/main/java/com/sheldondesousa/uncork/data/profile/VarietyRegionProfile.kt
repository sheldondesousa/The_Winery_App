package com.sheldondesousa.uncork.data.profile

import com.sheldondesousa.uncork.data.knowledge.TanninLevels
import com.sheldondesousa.uncork.data.knowledge.MissingData
import androidx.room.ColumnInfo
import androidx.room.Entity

@Entity(primaryKeys = ["country", "province", "variety"])
data class VarietyRegionProfile(
    val country: String,
    val province: String,
    val variety: String,
    val body: String?,
    val tannin: String?,
    val acidity: String?,
    val flavorNotes: List<String>,
    val generatedBy: String,
    val generatedAt: String,
    val source: String,
    val cachedWineName: String? = "Unknown",
    val cachedWinery: String? = "Unknown",
    val cachedSuggestedPairing: String? = "Unknown",
    val webSummary: String? = "Unknown",
    val tanninOriginal: String? = "Unknown",
    @ColumnInfo(defaultValue = "0") val tanninLimitedEvidence: Boolean = false,
)

/** Apply before storing so new cache/seed rows cannot reintroduce null or blank factual cells. */
fun VarietyRegionProfile.withUnknownMissingValues(): VarietyRegionProfile = copy(
    country = MissingData.text(country), province = MissingData.text(province), variety = MissingData.text(variety),
    body = MissingData.text(body), tannin = TanninLevels.normalize(tannin), acidity = MissingData.text(acidity),
    flavorNotes = MissingData.list(flavorNotes), generatedBy = MissingData.text(generatedBy),
    generatedAt = MissingData.text(generatedAt), source = MissingData.text(source),
    cachedWineName = MissingData.text(cachedWineName), cachedWinery = MissingData.text(cachedWinery),
    cachedSuggestedPairing = MissingData.text(cachedSuggestedPairing), webSummary = MissingData.text(webSummary),
    tanninOriginal = MissingData.text(tanninOriginal.takeIf(MissingData::isKnown) ?: tannin),
)
