package com.sheldondesousa.uncork.model

import com.sheldondesousa.uncork.data.chatsearch.ChatSearchFilters

/** Gemma proposes intent/entities; the app validates provenance and maps intent to an evidence source. */
internal object ChatEntityExtraction {
    fun validate(request: ChatSearchRequest, explicit: ChatSearchFilters, candidates: ChatSearchFilters,
                 previous: ChatSearchFilters, references: List<ChatReferenceLocation>): ChatSearchFilters {
        fun selected(proposed: List<String>, required: List<String>, allowed: List<String>, normalize: Boolean = true): List<String> {
            fun key(s: String) = s.chatNormalized()
            require(proposed.all { value -> (required.ifEmpty { allowed }).any { key(it) == key(value) } }) { "Ungrounded entity" }
            return required.ifEmpty { proposed.map { value -> allowed.first { key(it) == key(value) } } }
                .map { if (normalize) key(it) else it }.distinct()
        }
        val countries = selected(listOf(request.country).filter(String::isNotBlank), explicit.countries,
            candidates.countries + previous.countries + references.map { it.country })
        val regions = selected(listOf(request.region).filter(String::isNotBlank), explicit.provinces,
            candidates.provinces + previous.provinces + references.map { it.region })
        val subRegions = selected(listOf(request.subRegion).filter(String::isNotBlank), explicit.subRegions,
            candidates.subRegions + previous.subRegions + references.map { it.subRegion })
        val grapes = selected(request.grapes, explicit.grapes, candidates.grapes + previous.grapes)
        val wineries = selected(request.wineries, explicit.wineries, candidates.wineries, normalize = false)
        if (references.isNotEmpty() && regions.any { region -> references.any { it.region.chatNormalized() == region } }) {
            require(references.any { row -> (countries.isEmpty() || row.country.chatNormalized() in countries) &&
                (regions.isEmpty() || row.region.chatNormalized() in regions) &&
                (subRegions.isEmpty() || row.subRegion.chatNormalized() in subRegions) }) { "Conflicting contextual locations" }
            require(references.filter { it.region.isNotBlank() }.map { it.country to it.region }.distinct().size <= 1 || explicit.provinces.isNotEmpty()) { "Ambiguous contextual region" }
        }
        // A supplied rating may not silently disappear or change during extraction.
        require(request.minimumRating == null || request.minimumRating == (explicit.minRating ?: candidates.minRating))
        require(request.maximumRating == null || request.maximumRating == (explicit.maxRating ?: candidates.maxRating))
        require(candidates.minRating == null || explicit.minRating != null || request.minimumRating != null) { "Missing contextual rating" }
        require(candidates.maxRating == null || explicit.maxRating != null || request.maximumRating != null) { "Missing contextual rating" }
        val intent = request.intent.ifBlank { when (request.sourceType) {
            "production" -> "production"; "wine_review" -> "reviews"; "winery" -> "wineries"
            "grape_profile" -> "grape_info"; "regional_profile" -> "regional_style"; else -> ""
        } }
        if (intent in setOf("reviews", "wineries") && explicit.wineries.isEmpty() && candidates.wineries.isNotEmpty()) {
            require(request.wineries.isNotEmpty()) { "Missing contextual wineries" }
        }
        val source = when (intent) {
            "production" -> "production"
            "reviews" -> "wine_review"
            "wineries" -> if (grapes.isEmpty()) "winery" else "wine_review" // Directory entries cannot prove grapes grown.
            "grape_info" -> if (countries.isEmpty() && regions.isEmpty() && subRegions.isEmpty()) "grape_profile" else "regional_profile"
            "regional_style" -> "regional_profile"
            else -> error("Unknown search intent")
        }
        // Model-only contextual entities are optional, but omitting the subject of a short follow-up needs clarification.
        if (explicit.grapes.isEmpty() && explicit.wineries.isEmpty() && grapes.isEmpty() && wineries.isEmpty() &&
            countries.isEmpty() && regions.isEmpty() && subRegions.isEmpty() &&
            (candidates.grapes.isNotEmpty() || candidates.provinces.isNotEmpty() || candidates.wineries.isNotEmpty())) {
            error("Missing contextual entities")
        }
        return ChatSearchFilters(countries, regions, subRegions, grapes, explicit.minRating ?: request.minimumRating,
            explicit.maxRating ?: request.maximumRating, source, wineries)
    }
}
