package com.sheldondesousa.uncork.model

import com.sheldondesousa.uncork.data.chatsearch.ChatSearchFilters

/** Conservative extraction: numbers stay exact filters, never semantic approximations. */
internal object ChatSearchQuery {
    fun parse(query: String, countries: List<String>, provinces: List<String>, subRegions: List<String>, grapes: List<String>): ChatSearchFilters {
        val normalized = query.chatNormalized()
        fun mentioned(values: List<String>, text: String = normalized) = values.filter { " $text ".contains(" ${it.chatNormalized()} ") }
            .sortedByDescending { it.length }.filter { candidate ->
                values.none { other -> other.length > candidate.length && " $text ".contains(" ${other.chatNormalized()} ") &&
                    " ${other.chatNormalized()} ".contains(" ${candidate.chatNormalized()} ") }
            }.map { it.chatNormalized() }.distinct()
        val explicitCountries = mentioned(countries)
        val provinceKeys = mentioned(provinces).filterNot { it in explicitCountries }
        val subRegionKeys = mentioned(subRegions).filterNot { it in explicitCountries }
        // "British Columbia" and "New Mexico" name provinces, not the UK and Mexico.
        var countryText = java.text.Normalizer.normalize(query, java.text.Normalizer.Form.NFD)
            .replace(Regex("\\p{M}+"), "").replace(Regex("[^A-Za-z0-9 ]"), " ").replace(Regex("\\s+"), " ")
        (provinceKeys + subRegionKeys).sortedByDescending { it.length }.forEach { place ->
            countryText = Regex("(?i)(^| )${Regex.escape(place)}(?= |$)").replace(countryText, " ")
        }
        val countryKeys = (mentioned(countries, countryText.chatNormalized()) + CountryMentions.find(countryText).map { it.chatNormalized() }).distinct()
        val grapeKeys = (mentioned(grapes) + com.sheldondesousa.uncork.data.reviews.GrapeVarietyLookup
            .findMentioned(query).flatMap { it.databaseNames }.map { it.chatNormalized() }).distinct()
        val rating = ratings(query)
        return ChatSearchFilters(countryKeys, provinceKeys, subRegionKeys, grapeKeys,
            rating.first, rating.second,
            when {
                rating.first != null || rating.second != null || ReviewIntent.asksForReviews(query) -> "wine_review"
                ProductionIntent.asksHowMade(query) -> "production"
                WineryIntent.asksAboutWineries(query) -> "winery"
                // General wine knowledge should not rank every individual review and winery.
                countryKeys.isNotEmpty() || provinceKeys.isNotEmpty() || subRegionKeys.isNotEmpty() -> "regional_profile"
                else -> "grape_profile"
            })
    }

    fun ratings(query: String): Pair<Int?, Int?> {
        val q = query.lowercase()
        val number = "(100|[1-9][0-9])"
        fun find(pattern: String) = Regex(pattern).find(q)?.groupValues?.get(1)?.toIntOrNull()
        val range = Regex("\\b(?:between\\s+)?$number\\s*(?:-|–|—|to|and)\\s*$number\\b").find(q)
        if (range != null) return range.groupValues[1].toInt() to range.groupValues[2].toInt()
        val minimum = find("(?:at least|minimum(?: of)?|no less than|>=|≥)\\s*$number\\b")
            ?: find("\\b$number\\s*\\+")
            ?: find("\\b$number\\s*(?:points?\\s*)?(?:or (?:more|above|higher)|and (?:up|above))\\b")
            ?: find("(?:above|over|more than|>)\\s*$number\\b")?.plus(1)
        val maximum = find("(?:at most|maximum(?: of)?|no more than|<=|≤)\\s*$number\\b")
            ?: find("\\b$number\\s*(?:points?\\s*)?or (?:less|below|lower)\\b")
            ?: find("(?:below|under|less than|<)\\s*$number\\b")?.minus(1)
        val exact = if (minimum == null && maximum == null) find("(?:rated|rating(?: of)?|score(?: of)?)\\s*$number\\b")
            ?: find("\\b$number\\s*(?:points?|pts)\\b") else null
        return (minimum ?: exact) to (maximum ?: exact)
    }

    fun usesOriginalSearch(query: String): Boolean = supplementsExact(query) ||
        ReviewIntent.asksForReviews(query) || WineryIntent.asksAboutWineries(query)

    fun supplementsExact(query: String): Boolean = ratings(query).let { it.first != null || it.second != null }
}
