package com.sheldondesousa.uncork.model

import com.google.ai.edge.litertlm.OpenApiTool
import com.sheldondesousa.uncork.data.chatsearch.ChatSearchFilters
import org.json.JSONObject

/** Declaration only: manual tool calling lets the app validate before executing any lookup. */
internal object ChatSearchTool : OpenApiTool {
    const val NAME = "search_wine_knowledge"
    override fun getToolDescriptionJsonString(): String = """
      {"name":"search_wine_knowledge","description":"Search local verified wine records using embeddings within exact filters. Use the grounded search scope and conversation to resolve follow-ups. Never invent filters. Call this tool for general grape questions too; the app checks whether more detail is required.",
       "parameters":{"type":"object","properties":{
         "query":{"type":"string","description":"Standalone semantic search question"},
         "intent":{"type":"string","enum":["grape_info","regional_style","production","reviews","wineries"],"description":"Identify what the latest user message asks for, using the conversation summary"},
         "country":{"type":"string","description":"Country extracted from the summary and latest message; empty if not relevant"},
         "region":{"type":"string","description":"Region extracted from the summary and latest message; resolve there or that region"},
         "sub_region":{"type":"string","description":"Sub-region extracted from context, or empty"},
         "grapes":{"type":"array","items":{"type":"string"}},
         "wineries":{"type":"array","items":{"type":"string"}},
         "minimum_rating":{"type":"string","description":"Minimum score from scope, or empty"},
         "maximum_rating":{"type":"string","description":"Maximum score from scope, or empty"}
       },"required":["intent","grapes","country","region","wineries"],"additionalProperties":false}}
    """.trimIndent()
    override fun execute(paramsJsonString: String): String = error("Chat tools must be validated and executed manually")

    fun parse(args: Map<String, Any?>): ChatSearchRequest {
        require(args["intent"] is String || args["source_type"] is String)
        require(args.keys.all { it in setOf("intent", "query", "source_type", "country", "region", "sub_region", "grapes", "wineries", "minimum_rating", "maximum_rating", "clarification") })
        fun text(key: String): String {
            val raw = args[key] ?: ""
            val scalar = if (key in setOf("country", "region", "sub_region") && raw is List<*>) {
                require(raw.size <= 1) { "Ambiguous $key" }; raw.singleOrNull() ?: ""
            } else raw
            return (scalar as? String)?.trim()?.also { require(it.length <= 400) } ?: error("Invalid $key")
        }
        fun names(key: String): List<String> {
            val raw = args[key]
            val list = when (raw) {
                null -> emptyList<Any?>()
                is String -> listOf(raw)
                is List<*> -> raw
                else -> error("Invalid $key")
            }
            require(list.size <= 10)
            return list.map { (it as? String)?.trim()?.also { name -> require(name.length <= 180) } ?: error("Invalid $key") }
                .filter(String::isNotBlank).distinct()
        }
        fun rating(key: String): Int? = text(key).takeIf(String::isNotBlank)?.let { value -> value.toInt().also { require(it in 0..100) } }
        return ChatSearchRequest(text("query"), text("source_type"), text("country"), text("region"), text("sub_region"), names("grapes"), names("wineries"), text("clarification"), rating("minimum_rating"), rating("maximum_rating"), text("intent"))
    }
}

internal data class ChatSearchRequest(
    val query: String, val sourceType: String, val country: String = "", val region: String = "", val subRegion: String = "",
    val grapes: List<String> = emptyList(), val wineries: List<String> = emptyList(), val clarification: String = "",
    val minimumRating: Int? = null, val maximumRating: Int? = null, val intent: String = "",
)

/** Only query-derived entities and names from verified search hits may constrain a tool request. */
internal data class ChatSearchScope(val filters: ChatSearchFilters) {
    fun description(references: List<ChatReferenceLocation> = emptyList()): String = JSONObject().apply {
        put("source_type", filters.sourceType); put("countries", org.json.JSONArray(filters.countries))
        put("regions", org.json.JSONArray(filters.provinces)); put("sub_regions", org.json.JSONArray(filters.subRegions))
        put("grapes", org.json.JSONArray(filters.grapes)); put("wineries", org.json.JSONArray(filters.wineries))
        put("minimum_rating", filters.minRating); put("maximum_rating", filters.maxRating)
        put("verified_reference_locations", org.json.JSONArray(references.map { JSONObject().put("country", it.country).put("region", it.region).put("sub_region", it.subRegion) }))
    }.toString()

    fun validate(request: ChatSearchRequest, references: List<ChatReferenceLocation> = emptyList()): ChatSearchFilters {
        require(request.query.isNotBlank())
        require(request.sourceType == filters.sourceType) { "Wrong evidence type" }
        fun allowed(values: List<String>, scope: List<String>) {
            require(values.all { value -> scope.any { it.chatNormalized() == value.chatNormalized() } }) { "Ungrounded search filter" }
        }
        fun location(existing: List<String>, proposed: String, choices: List<String>): List<String> {
            if (existing.isNotEmpty()) { allowed(listOf(proposed).filter(String::isNotBlank), existing); return existing }
            if (proposed.isBlank()) return emptyList()
            require(choices.any { it.chatNormalized() == proposed.chatNormalized() }) { "Ungrounded reference location" }
            return listOf(proposed.chatNormalized())
        }
        val countries = location(filters.countries, request.country, references.map { it.country })
        val regions = location(filters.provinces, request.region, references.map { it.region })
        val subRegions = location(filters.subRegions, request.subRegion, references.map { it.subRegion })
        val addedLocation = countries != filters.countries || regions != filters.provinces || subRegions != filters.subRegions
        if (addedLocation) {
            require(references.any { row ->
                (countries.isEmpty() || row.country.chatNormalized() in countries) &&
                    (regions.isEmpty() || row.region.chatNormalized() in regions) &&
                    (subRegions.isEmpty() || row.subRegion.chatNormalized() in subRegions)
            }) { "Conflicting reference locations" }
            require(references.map { listOf(it.country, it.region, it.subRegion) }.distinct().count { row -> row[1].isNotBlank() || row[2].isNotBlank() } <= 1) { "Ambiguous reference location" }
        }
        allowed(request.grapes, filters.grapes); allowed(request.wineries, filters.wineries)
        require(request.minimumRating == null || request.minimumRating == filters.minRating)
        require(request.maximumRating == null || request.maximumRating == filters.maxRating)
        // Required grounded constraints cannot be omitted by the model, nor relaxed after zero results.
        return filters.copy(countries = countries, provinces = regions, subRegions = subRegions)
    }
}


internal data class ChatReferenceLocation(val country: String, val region: String, val subRegion: String) {
    companion object {
        /** Structured current-source fields only; never infer a location from a generated answer. */
        fun fromVerifiedRecord(type: String, record: JSONObject, country: String?, region: String?, subRegion: String?): ChatReferenceLocation? {
            fun known(value: String?) = value.orEmpty().takeUnless { it.isBlank() || it.equals("Unknown", true) }.orEmpty()
            val location = if (type == "grape_profile") ChatReferenceLocation(
                known(record.optString("origin_country")), known(record.optString("origin_region")), "",
            ) else ChatReferenceLocation(known(country), known(region), known(subRegion))
            return location.takeIf { it.country.isNotBlank() || it.region.isNotBlank() || it.subRegion.isNotBlank() }
        }
    }
}

internal class ChatSearchScopeResolver(
    private val countries: List<String>, private val provinces: List<String>, private val subRegions: List<String>,
    private val grapes: List<String>, private val wineries: List<String>,
) {
    private val wineryKeys = wineries.map { it to " ${it.chatNormalized()} " }

    fun locationLabel(filters: ChatSearchFilters): String =
        (filters.subRegions + filters.provinces + filters.countries).distinct().joinToString(", ") { key ->
            (subRegions + provinces + countries).firstOrNull { it.chatNormalized() == key.chatNormalized() } ?: key
        }

    fun explicitPlace(query: String): ChatSearchFilters? {
        val cleaned = query.chatNormalized().replace(Regex("^(?:no|actually|i meant|in|from)(?: in| from)? +"), "")
        val directName = (countries + provinces + subRegions).any { it.chatNormalized() == cleaned }
        val countryAlias = canonicalCountry(cleaned) != null
        if (!directName && !countryAlias) return null
        return ChatSearchQuery.parse(canonicalCountry(cleaned) ?: cleaned, countries, provinces, subRegions, grapes)
    }

    fun resolve(query: String, remembered: ChatSearchFilters, verifiedWineryNames: List<String>): ChatSearchScope {
        val explicit = ChatSearchQuery.parse(ChatGrapeNames.canonicalQuestion(query), countries, provinces, subRegions, grapes)
        val queryKey = " ${query.chatNormalized()} "
        val referenceWords = setOf("there", "here", "it", "its", "this", "that", "these", "those", "them", "history", "wine", "wines", "region", "unknown", "other", "production", "review", "reviews")
        val namedWineries = wineryKeys.asSequence().filter { (name, key) ->
            queryKey.contains(key) && (name.chatNormalized() !in referenceWords ||
                Regex("(?i)\\b(?:named|called)\\s+${Regex.escape(name)}\\b").containsMatchIn(query) ||
                query.contains("\"$name\"", ignoreCase = true))
        }.map { it.first }.take(10).toList()
        val newPlace = explicit.countries.isNotEmpty() || explicit.provinces.isNotEmpty() || explicit.subRegions.isNotEmpty()
        val newGrape = explicit.grapes.isNotEmpty() && explicit.grapes != remembered.grapes
        val followUp = query.chatNormalized().split(' ').size <= 7 &&
            Regex("^(and|what about|how about|any reviews|more|there|it|i meant|in |from )").containsMatchIn(query.chatNormalized())
        var source = if (followUp && !ReviewIntent.asksForReviews(query) && !ProductionIntent.asksHowMade(query) && !WineryIntent.asksAboutWineries(query))
            remembered.sourceType ?: explicit.sourceType else explicit.sourceType
        val scopedGrapes = explicit.grapes.ifEmpty { remembered.grapes }
        if (source == "winery" && scopedGrapes.isNotEmpty()) source = "wine_review"
        // A fully stated new subject is not an implicit continuation of the old grape's location.
        val newSubject = explicit.grapes.isNotEmpty() && !followUp && (newGrape || source != remembered.sourceType)
        val inheritPlace = !newPlace && !newSubject
        if (source == "grape_profile" && (newPlace || inheritPlace &&
                (remembered.countries.isNotEmpty() || remembered.provinces.isNotEmpty() || remembered.subRegions.isNotEmpty()))) source = "regional_profile"
        return ChatSearchScope(explicit.copy(
            countries = if (inheritPlace) remembered.countries else explicit.countries,
            provinces = if (inheritPlace) remembered.provinces else explicit.provinces,
            subRegions = if (inheritPlace) remembered.subRegions else explicit.subRegions,
            grapes = scopedGrapes,
            wineries = namedWineries.ifEmpty { if (newPlace || newGrape || newSubject) emptyList() else verifiedWineryNames },
            sourceType = source,
            minRating = explicit.minRating ?: if (followUp) remembered.minRating else null,
            maxRating = explicit.maxRating ?: if (followUp) remembered.maxRating else null,
        ))
    }

}
