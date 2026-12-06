package com.sheldondesousa.uncork.model

import com.sheldondesousa.uncork.data.knowledge.MissingData
import com.sheldondesousa.uncork.data.knowledge.InternalGrapeProfile
import com.sheldondesousa.uncork.data.knowledge.GrapeLookup
import com.sheldondesousa.uncork.data.knowledge.ResolvedProduction
import com.sheldondesousa.uncork.data.knowledge.WineProduction
import com.sheldondesousa.uncork.data.knowledge.WineryLocation
import com.sheldondesousa.uncork.data.reviews.CountryReviewCount
import com.sheldondesousa.uncork.data.reviews.GrapeWineriesSample
import com.sheldondesousa.uncork.data.reviews.VarietyCountryDigest
import com.sheldondesousa.uncork.data.reviews.WineryWine
import com.sheldondesousa.uncork.data.reviews.WineryWinesSample
import com.sheldondesousa.uncork.ui.conversation.WineSuggestion
import com.sheldondesousa.uncork.ui.conversation.WineSuggestionSource

/**
 * The typical style of a grape in one region, from the app's saved country/province/variety profiles. These were
 * worked out from reviewer wording, so they are what wine enthusiasts say, not verified facts about the grape.
 */
data class KaggleExtractedProfile(
    val body: String?,
    val tannin: String?,
    val acidity: String?,
    val flavorNotes: List<String>,
    val province: String = "",
    val country: String = "",
    /** The wine's own region has no row; this row is from another place and must be said so. */
    val otherPlace: Boolean = false,
)

/**
 * Builds the "facts note" handed to Gemma when the user opens a conversation about one wine. Each block
 * is labelled with how far it can be trusted (see wine_discussion_instruction.txt): wine facts are
 * verified for this bottle, grape notes and region style describe the grape in general. Gemma's own
 * knowledge is the fourth, least trusted layer and is not part of the note.
 */
object WineFactsNote {
    private const val MAX_REVIEW_CHARS = 600
    private const val MAX_GRAPES = 3

    /** Stops Gemma from claiming what a winery is known for: the directory holds names and places only. */
    const val LOCATION_ONLY = "The directory lists location only. Do not say what a winery is known for unless the context says so."
    private const val MAX_WINE_REVIEW_CHARS = 160

    /** Heading of the Kaggle section. The facts note (warm-up) and the per-turn context both get it from here. */
    const val KAGGLE_LABEL = "Grape_Profile_Kaggle_Extracted"
    const val KAGGLE_PROVENANCE =
        "$KAGGLE_LABEL: Begin answer with \"Some enthusiasts from [region, country] say...\", using the region and country on the row. " +
            "Leave out any the row does not give; a row with neither begins \"Some enthusiasts say...\"."

    /** Added to a reply that used the Kaggle section but never credited enthusiasts. */
    const val ENTHUSIAST_FALLBACK = "These are enthusiast opinions, not verified facts."

    fun build(
        wine: WineSuggestion,
        grapes: GrapeLookup = GrapeLookup.NONE,
        regionStyles: List<KaggleExtractedProfile> = emptyList(),
        reviews: VarietyCountryDigest? = null,
        winery: List<WineryLocation> = emptyList(),
        otherCountries: List<CountryReviewCount> = emptyList(),
        /** The wine's own country or region is not known, so Gemma must ask for it before describing the grape. */
        askForPlace: Boolean = false,
    ): String = buildString {
        appendLine("WINE FACTS (verified for this bottle)")
        appendLine("Where this came from: ${wine.source.provenance()}")
        field("Name", wine.name)
        field("Winery", wine.winery.takeUnless { it == wine.name })
        field("Country", wine.country)
        field("Region", wine.province)
        field("Variety", wine.variety)
        field("Type", wine.wineType)
        wine.rating?.let { appendLine("Critic score: $it") }
        field("Body", wine.body)
        field("Tannin", wine.tannin)
        field("Acidity", wine.acidity)
        field("Sweetness", wine.sweetness)
        field("Flavour notes", wine.flavorNotes)
        field("Critic review", wine.reviewSummary.truncated())
        field("Web summary", wine.webSummary.truncated())

        if (winery.isNotEmpty()) {
            appendLine()
            appendLine("Wineries_Directory (a reference list of wineries and their regions; not complete)")
            winery.forEach { appendLine("- ${it.winery}: ${it.place}, ${it.country}") }
            appendLine(LOCATION_ONLY)
        }

        if (grapes.grapes.isNotEmpty()) {
            appendLine()
            appendLine("Grape_Profile_Internal (about the grape in general, not this bottle)")
            grapes.blendNote?.let { appendLine(it) }
            grapes.grapes.take(MAX_GRAPES).forEach { appendGrape(it) }
        } else if (grapes.blendNote != null && !askForPlace) {
            appendLine()
            appendLine("Grape_Profile_Internal")
            appendLine(grapes.blendNote)
        } else if (askForPlace) {
            appendLine()
            appendLine("Grape_Profile_Internal")
            appendLine("This grape has no notes here, and the wine's country or region is not known. Before describing it, ask the user which country or region they mean.")
        } else if (regionStyles.none { it.hasAnyValue() }) {
            appendLine()
            appendLine("Grape_Profile_Internal")
            appendLine("No notes were found for this variety. Do not invent details about it.")
        }

        // Order of trust for body, tannin and acidity: the grape notes first. Region style (what enthusiasts say) is
        // only given when there are no grape notes; if neither exists the model uses its own knowledge.
        if (grapes.grapes.isEmpty() && regionStyles.any { it.hasAnyValue() }) {
            appendLine()
            append(kaggleExtractedBlock(
                regionStyles, wine.variety,
                askedPlace = if (wine.country.isKnownPlace()) placeLabel(wine.country, wine.province.takeIf { it.isKnownPlace() }.orEmpty()) else "",
                placeStyle = if (!wine.province.isKnownPlace() && wine.country.isKnownPlace()) PlaceStyle.COUNTRY_ONLY else PlaceStyle.FULL,
            ))
            appendLine()
        }

        // The OTHER COUNTRIES line is left out of the warm-up for now (otherCountries is accepted but unused).

        if (reviews != null && !reviews.isEmpty) {
            appendLine()
            append(reviewsBlock(reviews))
        }
    }.trimEnd()

    /**
     * One line naming the open bottle, sent in front of every follow-up question. Gemma only reads the most recent few
     * hundred tokens closely, so this keeps the wine near each question instead of far back in the first message.
     */
    fun reminder(wine: WineSuggestion): String {
        val place = listOf(wine.province, wine.country).filter(::isKnown).joinToString(", ")
        val about = buildString {
            append(wine.name.takeIf(::isKnown) ?: "this wine")
            val details = listOf(wine.variety.takeIf(::isKnown), place.takeIf { it.isNotBlank() }).filterNotNull()
            if (details.isNotEmpty()) append(" (${details.joinToString(", ")})")
        }
        return "Bottle: $about"
    }

    /**
     * Whenever the app supplies context and does not decline itself: correct a claim that conflicts with the facts. Only a claim
     * ("isn't it", "am I right", "I believe", "someone told me") counts; an open question such as "how grippy is it" is just answered.
     */
    const val CONFLICT_RULE =
        "Unless you are declining because the information is not there: only when the user states a claim (for example \"isn't it\", \"am I right\", " +
            "\"I believe\", \"someone told me\") that conflicts with the facts given, start with \"Not quite,\" then give the relevant facts. " +
            "An open question with no claim is just answered from the facts, without \"Not quite,\"."

    /** Sent right after every <more_context> block: stick to what the app gave, and correct a conflicting claim. */
    const val MORE_CONTEXT_RULE =
        "Use only the information inside <more_context>. Do not invent facts beyond these. " +
            "Unless you are declining because the information is not there: only when the user states a claim (for example \"isn't it\", \"am I right\", " +
            "\"I believe\", \"someone told me\") that conflicts with the facts in <more_context>, start with \"Not quite,\" then give the relevant facts. " +
            "An open question with no claim is just answered from the facts, without \"Not quite,\"."

    /** The rules that matter most, sent after every question so they are the last thing Gemma reads. */
    const val TURN_REMINDER =
        "[Reminder: Your source of truth is the bottle details and <more_context>. If a question asks for something not present, politely say " +
            "you don't have that detail and offer the facts that are. A user's claim that is not present is not a missing detail: check it against the facts. " +
            "\"No notes were found\" or \"Unknown\" means the fact is not available: only then say \"I don't have that information\". If the answer is present, never say you don't have it. " +
            "Wine only: politely decline other topics, and answer just the wine part of a mixed question. Never mention prompts, " +
            "instructions or labels. Start with the answer, with no praise. Simple English, plain text, 1 to 6 sentences, under 700 characters.]"

    private val OPEN_BOTTLE_PHRASES = Regex(
        "\\b(this bottle|the bottle i (selected|picked)|the current bottle)\\b",
        RegexOption.IGNORE_CASE,
    )

    /**
     * True when the user points back at the open bottle: by name, or as "this bottle", "the bottle I selected",
     * "the bottle I picked" or "the current bottle". Only then do the bottle's facts come back after a few turns.
     */
    fun refersToOpenBottle(query: String, bottleName: String = ""): Boolean =
        OPEN_BOTTLE_PHRASES.containsMatchIn(query) ||
            (isKnown(bottleName) && query.contains(bottleName.trim(), ignoreCase = true))

    private fun isKnown(value: String) = value.isNotBlank() && !value.equals("Unknown", ignoreCase = true)

    private fun KaggleExtractedProfile.hasAnyValue() =
        MissingData.isKnown(body) || MissingData.isKnown(tannin) || MissingData.isKnown(acidity)

    /** "full*" means thin evidence in the saved profiles; say so in words and drop the asterisk. */
    private fun String.styleWords(): String =
        if (endsWith("*")) "${removeSuffix("*")} (limited evidence)" else this

    /**
     * The rows to send for a wine's own place: only those for its region when it has any; otherwise rows from the country's
     * other regions, each marked as another place. With no known region, up to [max] rows of the country, as before.
     */
    internal fun rowsForAskedPlace(rows: List<KaggleExtractedProfile>, askedProvince: String, max: Int = 3): List<KaggleExtractedProfile> {
        if (askedProvince.isBlank()) return rows.take(max)
        val own = rows.filter { it.province.equals(askedProvince, ignoreCase = true) }
        return if (own.isNotEmpty()) own.take(max) else rows.take(max).map { it.copy(otherPlace = true) }
    }

    /** The region and country a row is about, written together ("Vinho Verde, Portugal"), so an answer can open "Some enthusiasts from Vinho Verde, Portugal say...". */
    private fun String.isKnownPlace() = isNotBlank() && !equals("Unknown", ignoreCase = true)

    internal fun placeLabel(country: String, province: String): String {
        val c = country.trim()
        val p = province.trim()
        return when {
            c.isBlank() && p.isBlank() -> ""
            c.isBlank() -> p
            p.isBlank() || p.equals(c, ignoreCase = true) -> c
            p.equals("$c Other", ignoreCase = true) || p.equals("Other", ignoreCase = true) -> c
            else -> "$p, $c"
        }
    }

    /**
     * Region style for a grape: what wine enthusiasts say about body, tannin and acidity in a country, one line per
     * province. The heading tells the model to credit enthusiasts and not state it as fact.
     */
    fun kaggleExtractedBlock(
        styles: List<KaggleExtractedProfile>,
        grape: String,
        askedPlace: String = "",
        placeStyle: PlaceStyle = PlaceStyle.FULL,
    ): String = buildString {
        val rows = styles.filter { it.hasAnyValue() }
        appendLine(KAGGLE_PROVENANCE)
        // The rows are looked up for the wine's own place. Another place is only offered when the wine's own has none, and
        // the first such row opens by saying so. The rules are written into the data, so Gemma copies words and does not
        // have to follow a rule.
        var saidNoReviews = false
        rows.forEach { style ->
            // The place entities of the row, written as data and only what is known: region and country, or the country alone
            // when the wine's region is unknown.
            val entities = buildList {
                val country = style.country.trim()
                val region = style.province.trim().takeUnless { it.isBlank() || it.equals(country, ignoreCase = true) || it.equals("$country Other", ignoreCase = true) || it.equals("Other", ignoreCase = true) }
                val countryOnly = !style.otherPlace && placeStyle == PlaceStyle.COUNTRY_ONLY
                if (region != null && !countryOnly) add("region: $region")
                if (country.isNotBlank()) add("country: $country")
            }
            val facts = buildList {
                style.body?.takeIf(MissingData::isKnown)?.let { add("body ${it.styleWords()}") }
                style.tannin?.takeIf { it.isNotBlank() && !it.equals("Unknown", true) }?.let { add("tannin ${it.styleWords()}") }
                style.acidity?.takeIf(MissingData::isKnown)?.let { add("acidity ${it.styleWords()}") }
                if (style.flavorNotes.any(MissingData::isKnown)) add("flavours ${style.flavorNotes.filter(MissingData::isKnown).joinToString(", ")}")
            }
            val line = (entities + facts).joinToString("; ")
            if (style.otherPlace && askedPlace.isNotBlank() && !saidNoReviews) {
                saidNoReviews = true
                appendLine("- I don't have information for $askedPlace, but these are from another place. $line")
            } else {
                appendLine("- $line")
            }
        }
    }.trimEnd()

    /**
     * The app's own reply when there is no exact match for the wine's region or country: "I don't have information for
     * <the wine's place>, but some enthusiasts from <region, country> say: ...". Null when no row is from another place.
     */
    fun otherPlaceReply(styles: List<KaggleExtractedProfile>, askedPlace: String): String? {
        val rows = styles.filter { it.otherPlace && it.hasAnyValue() }
        if (rows.isEmpty() || askedPlace.isBlank()) return null
        return rows.mapIndexed { i, style ->
            val place = placeLabel(style.country, style.province)
            val facts = buildList {
                style.body?.takeIf(MissingData::isKnown)?.let { add("body ${it.styleWords()}") }
                style.tannin?.takeIf { it.isNotBlank() && !it.equals("Unknown", true) }?.let { add("tannin ${it.styleWords()}") }
                style.acidity?.takeIf(MissingData::isKnown)?.let { add("acidity ${it.styleWords()}") }
                if (style.flavorNotes.any(MissingData::isKnown)) add("flavours ${style.flavorNotes.filter(MissingData::isKnown).joinToString(", ")}")
            }.joinToString("; ")
            if (i == 0) "I don't have information for $askedPlace, but some enthusiasts from $place say: $facts." else "Some enthusiasts from $place say: $facts."
        }.joinToString(" ")
    }

    /** How a row names its place: region and country, or the country alone when the wine's region is unknown. */
    enum class PlaceStyle { FULL, COUNTRY_ONLY }

    /** A few reviews picked at random across the grape's reviews in a country, with a heading and tags. Sent only when the user asks what people say. */
    fun reviewsBlock(reviews: VarietyCountryDigest): String = buildString {
        appendLine(
            "WHAT WINE ENTHUSIASTS SAY (${reviews.bands.sumOf { it.reviews.size }} critic reviews of ${reviews.variety} from " +
                "${reviews.country}, picked at random. " +
                "About the grape in that country, not this bottle)",
        )
        appendLine("<reviews variety=\"${reviews.variety}\" country=\"${reviews.country}\">")
        reviews.bands.flatMap { it.reviews }.forEach { review ->
            appendLine("- [${review.province}] ${review.excerpt}")
        }
        appendLine("</reviews>")
    }.trimEnd()

    /** The countries with the most reviews of a grape, for Gemma to offer after it answers. */
    fun otherCountriesLine(countries: List<CountryReviewCount>, grape: String): String =
        "OTHER COUNTRIES with the most reviews of $grape (after you answer, offer to tell the user about $grape from one of these): " +
            countries.joinToString(", ") { "${it.country} (${it.reviewCount} reviews)" }

    /** Wineries that have reviews of a grape: a small unranked sample, never "the best". */
    fun grapeWineriesBlock(grape: String, country: String?, sample: GrapeWineriesSample): String = buildString {
        val where = country?.takeIf { it.isNotBlank() }?.let { " in $it" }.orEmpty()
        appendLine(
            "WINERIES WITH $grape REVIEWS (a small, unranked sample of the ${sample.totalWineries} wineries$where that have " +
                "reviews of this grape in the reviews database; not the best wineries and not a complete list)",
        )
        sample.wineries.forEach { appendLine("- ${it.winery} (${it.province}, ${it.country}; ${it.reviewCount} review${if (it.reviewCount == 1) "" else "s"})") }
    }.trimEnd()

    /** The finished answer to "list N wineries for a grape": names, places and review counts, labelled as an unranked sample. */
    fun grapeWineriesList(grape: String, country: String?, sample: GrapeWineriesSample, more: Boolean = false, place: String? = null): String = buildString {
        val where = (place ?: country)?.takeIf { it.isNotBlank() }?.let { " in $it" }.orEmpty()
        appendLine("Here are ${sample.wineries.size}${if (more) " more" else ""} wineries$where with reviews of $grape. This is an unranked sample of ${sample.totalWineries} such wineries, not the best ones and not a complete list.")
        appendLine()
        sample.wineries.forEach {
            val place = listOf(it.province, it.country).filter { part -> part.isNotBlank() }.joinToString(", ")
            appendLine("• ${it.winery} ($place; ${it.reviewCount} review${if (it.reviewCount == 1) "" else "s"})")
        }
    }.trimEnd()

    /** Marks a lookup that found nothing. Alone, it becomes the fixed refusal; beside other notes, Gemma just sees the line. */
    const val NO_NOTES_MARK = "NO NOTES FOUND"
    fun noNotes(about: String): String = "$NO_NOTES_MARK\nNo notes were found for $about."

    /** Reviews the database holds for one named wine, sent in front of a question about what people say of it. */
    fun wineReviewsBlock(wines: List<WineryWine>): String = buildString {
        appendLine("WHAT WINE ENTHUSIASTS SAY about this wine (from the reviews database)")
        wines.forEach { w ->
            val facts = listOfNotNull(w.points?.let { "$it points" }, w.body.takeIf { it.isNotBlank() && !it.equals("Unknown", true) }, w.tannin.takeIf { it.isNotBlank() && !it.equals("Unknown", true) }?.let { "$it tannin" }, w.acidity.takeIf { it.isNotBlank() && !it.equals("Unknown", true) }?.let { "$it acidity" })
            appendLine("- ${w.name}${if (facts.isEmpty()) "" else " (${facts.joinToString("; ")})"}: ${w.review.take(MAX_REVIEW_CHARS)}")
        }
    }.trimEnd()

    /** The finished answer to "wines from this winery", from the reviews: an unranked sample with the details held for each. */
    fun wineryWinesList(sample: WineryWinesSample, more: Boolean = false): String = buildString {
        val country = sample.wines.firstOrNull()?.country?.takeIf { it.isNotBlank() }?.let { " ($it)" }.orEmpty()
        appendLine("Here are ${sample.wines.size}${if (more) " more" else ""} wines from ${sample.winery}$country in the reviews. This is an unranked sample of the ${sample.totalWines} listed, not the best ones and not a complete list.")
        sample.wines.forEach { w ->
            appendLine()
            val place = listOf(w.province, w.country).filter { it.isNotBlank() }.joinToString(", ")
            val style = listOf(w.body to "", w.tannin to " tannin", w.acidity to " acidity")
                .filter { (v, _) -> v.isNotBlank() && !v.equals("Unknown", true) && !v.equals("Not applicable", true) }.joinToString(", ") { (v, s) -> v + s }
            val facts = listOfNotNull(w.variety.takeIf { it.isNotBlank() }, place.takeIf { it.isNotBlank() }, w.points?.let { "$it points" }, style.takeIf { it.isNotBlank() })
            appendLine("• ${w.name} (${facts.joinToString("; ")})")
            if (w.review.isNotBlank()) appendLine("  \"${w.review.take(MAX_WINE_REVIEW_CHARS).trimEnd() + if (w.review.length > MAX_WINE_REVIEW_CHARS) "…" else ""}\"")
        }
    }.trimEnd()

    /** The finished answer to "list N wineries in a place", from the Wineries_Directory. */
    fun directoryWineriesList(
        wineries: List<WineryLocation>, where: String, total: Int, more: Boolean = false,
        /** A grape was asked about: the directory holds places only, so the list must not claim they make it. */
        grapeAsked: Boolean = false,
        /** The directory's own regions when a broad place was named ("Sonoma"). */
        covering: List<String> = emptyList(),
    ): String = buildString {
        val intro = if (grapeAsked) "The directory lists these wineries in $where. It does not say which grapes they make."
        else "Here are ${wineries.size}${if (more) " more" else ""} wineries in $where."
        appendLine("$intro This is an unranked sample of the $total listed, not the best ones and not a complete list." +
            if (covering.size > 1) " The place covers the listed regions ${covering.joinToString(", ")}." else "")
        appendLine()
        wineries.forEach { appendLine("• ${it.winery} (${listOf(it.place, it.country).filter { part -> part.isNotBlank() }.joinToString(", ")})") }
    }.trimEnd()

    /**
     * How a grape is made at a place, from the French wine production notes: each step with how common the practice is
     * and whether it is this place's own wording or inherited from a broader place. Says plainly when nothing is recorded.
     */
    fun productionBlock(grape: String, place: String, country: String, resolved: ResolvedProduction): String = buildString {
        val where = if (place == country) country else "$place, $country"
        if (resolved.facts.isEmpty()) {
            append("Wine_Production (how $grape is made in $where): no production notes are recorded for $grape yet. Say so, and do not guess how it is made there.")
            return@buildString
        }
        appendLine(
            "Wine_Production (how $grape is made in $where, from the app's French wine production notes; these are the only " +
                "production facts available, so for a step not listed say it is not recorded rather than guessing. The [bracketed tags] are for reference only: " +
                "do not repeat them, and do not say a step is common or varies by producer unless the fact itself says so)",
        )
        resolved.facts.forEach { fact ->
            val origin = if (fact.inherited) " (general to ${fact.from})" else ""
            appendLine("- ${WineProduction.stepLabel(fact.key)} [${WineProduction.statusLabel(fact.status)}]: ${fact.value}$origin")
        }
        if (resolved.sources.isNotEmpty()) append("Sources: ${resolved.sources.joinToString("; ")}")
    }.trimEnd()

    /** Entries from the Wineries_Directory, sent in front of a question about wineries. */
    fun wineriesBlock(wineries: List<WineryLocation>, what: String): String = buildString {
        appendLine("Wineries_Directory ($what; the directory is a reference list and is not complete)")
        wineries.forEach { appendLine("- ${it.winery}: ${it.place}, ${it.country}") }
        appendLine(LOCATION_ONLY)
    }.trimEnd()

    /** Notes for grapes the user asked about, sent in front of that question. */
    fun grapeBlock(grapes: List<InternalGrapeProfile>): String = buildString {
        appendLine("Grape_Profile_Internal (about the grape(s) the user just asked about, from the grape notes list)")
        grapes.forEach { appendGrape(it) }
    }.trimEnd()

    private fun StringBuilder.appendGrape(grape: InternalGrapeProfile) {
        appendLine("- ${grape.grape} (${grape.colour.lowercase()}): ${grape.summary}")
        listOf(
            "Body" to grape.body, "Acidity" to grape.acidity, "Tannin" to grape.tannin,
            "Aromas" to grape.aromas,
            "Ageing" to grape.ageing, "Origin" to grape.origin, "Known regions" to grape.keyRegions,
        ).filter { it.second.isNotBlank() }
            .joinTo(this, separator = " | ", prefix = "  ") { "${it.first}: ${it.second}" }
        appendLine()
    }

    private fun StringBuilder.field(label: String, value: String?) {
        if (value.isNullOrBlank() || value.equals("Unknown", ignoreCase = true) ||
            value.equals("Not applicable", ignoreCase = true)
        ) return
        appendLine("$label: $value")
    }

    private fun String.truncated(): String =
        if (length <= MAX_REVIEW_CHARS) this else take(MAX_REVIEW_CHARS).trimEnd() + "…"

    private fun WineSuggestionSource.provenance(): String = when (this) {
        WineSuggestionSource.KAGGLE -> "reviewed-wines database (critic review)"
        WineSuggestionSource.CACHE -> "saved earlier from a web search"
        WineSuggestionSource.WEB_SEARCH -> "live web search; details were taken from search snippets and may be incomplete"
        WineSuggestionSource.GEMMA -> "suggested by the AI and not verified; do not state its details as fact"
    }
}
