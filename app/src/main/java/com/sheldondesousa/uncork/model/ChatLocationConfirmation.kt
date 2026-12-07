package com.sheldondesousa.uncork.model

import com.sheldondesousa.uncork.data.chatsearch.ChatSearchFilters
import com.sheldondesousa.uncork.data.reviews.GrapeVarietyLookup

/** App-owned dialogue: no planner or vector search runs until the location is resolved. */
internal class ChatLocationConfirmation {
    internal data class Decision(val query: String, val scope: ChatSearchScope?, val prompt: String? = null, val forgetLocation: Boolean = false)
    private data class Pending(val query: String, val scope: ChatSearchScope, val proposed: ChatSearchFilters, val label: String, val waitingForPlace: Boolean = false)
    private var pending: Pending? = null
    fun clear() { pending = null }

    fun propose(query: String, scope: ChatSearchScope, location: ChatSearchFilters, label: String, ambiguous: Boolean = false): Decision {
        pending = Pending(query, scope, location, label, waitingForPlace = ambiguous)
        if (ambiguous) return Decision(query, null, "Which country or region do you mean?")
        val grape = GrapeVarietyLookup.findMentioned(ChatGrapeNames.canonicalQuestion(query)).firstOrNull()?.name
            ?: scope.filters.grapes.firstOrNull()?.replaceFirstChar { it.uppercase() } ?: "wine"
        val subject = when (scope.filters.sourceType) {
            "production" -> "$grape production"
            "wine_review" -> "$grape reviews or wineries"
            "winery" -> "wineries"
            else -> "$grape wines"
        }
        return Decision(query, null, "Are you referring to $subject in $label?")
    }

    fun resolve(query: String, remembered: ChatSearchFilters, resolver: ChatSearchScopeResolver, wineries: List<String>, askOnSubjectChange: Boolean = true): Decision {
        val normalized = query.chatNormalized()
        val current = resolver.resolve(query, remembered, wineries)
        val previous = pending
        if (previous != null) {
            val yes = normalized in setOf("yes", "yes please", "correct", "thats right", "that is right", "yep", "yeah")
            val no = normalized in setOf("no", "nope", "not there", "no thanks")
            if (yes && !previous.waitingForPlace) {
                pending = null
                return Decision("${previous.query} in ${previous.label}", ChatSearchScope(previous.scope.filters.copy(
                    countries = previous.proposed.countries, provinces = previous.proposed.provinces, subRegions = previous.proposed.subRegions,
                )))
            }
            if (no || yes && previous.waitingForPlace) {
                pending = previous.copy(waitingForPlace = true)
                return Decision(query, null, "Which country or region do you mean?", forgetLocation = true)
            }
            val placeOnly = resolver.explicitPlace(query)
            if (placeOnly != null) {
                pending = null
                return Decision("${previous.query} in ${resolver.locationLabel(placeOnly)}", ChatSearchScope(previous.scope.filters.copy(
                    countries = placeOnly.countries, provinces = placeOnly.provinces, subRegions = placeOnly.subRegions,
                )))
            }
            // A new full question replaces the pending confirmation, rather than being treated as yes/no.
            if (normalized.split(' ').size <= 3) return Decision(query, null, if (previous.waitingForPlace) "Which country or region do you mean?" else "Please say yes, no, or name the country or region you mean.")
            pending = null
        }
        val oldHasPlace = remembered.countries.isNotEmpty() || remembered.provinces.isNotEmpty() || remembered.subRegions.isNotEmpty()
        val newHasPlace = current.filters.countries.isNotEmpty() || current.filters.provinces.isNotEmpty() || current.filters.subRegions.isNotEmpty()
        if (askOnSubjectChange && oldHasPlace && !newHasPlace && current.filters.grapes.isNotEmpty()) {
            val label = resolver.locationLabel(remembered)
            return propose(query, current, remembered, label)
        }
        return Decision(query, current)
    }
}
