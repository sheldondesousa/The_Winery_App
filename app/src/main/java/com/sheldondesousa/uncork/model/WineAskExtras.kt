package com.sheldondesousa.uncork.model

import com.sheldondesousa.uncork.data.knowledge.GrapeProfileInternal
import com.sheldondesousa.uncork.data.knowledge.InternalGrapeProfile
import com.sheldondesousa.uncork.data.knowledge.ProductionGrape
import com.sheldondesousa.uncork.data.knowledge.ResolvedProduction
import com.sheldondesousa.uncork.data.knowledge.WineProduction
import com.sheldondesousa.uncork.data.knowledge.WineriesDirectory
import com.sheldondesousa.uncork.data.knowledge.WineryLocation
import com.sheldondesousa.uncork.data.reviews.CountryReviewCount
import com.sheldondesousa.uncork.data.reviews.GrapeVarietyLookup
import com.sheldondesousa.uncork.data.reviews.GrapeWineriesSample
import com.sheldondesousa.uncork.data.reviews.VarietyCountryDigest
import com.sheldondesousa.uncork.data.reviews.WineryWine
import com.sheldondesousa.uncork.data.reviews.WineryWinesSample

/** Extra context for one question in a chat: added in front of the question only when the question needs it. */
interface AskExtras {
    val usesSearchTool: Boolean get() = false
    suspend fun lookupWithContext(query: String, summary: String?): AskLookup = lookup(query)
    fun recordChatTurn(query: String, answer: String) {}
    fun spellingSuggestion(query: String): ChatSpellingSuggestion? = null
    fun replaceCorrectedSubject(question: String, correction: String): String = correction

    /** Blocks to add before [query], or null when the question needs nothing extra. */
    suspend fun forQuestion(query: String): String?

    /**
     * A finished list of wineries when the question asks for one ("list 5 wineries for Sangiovese in Italy"), written by
     * the app rather than by Gemma, which names only a few of the wineries it is given. Null when the question is not a list request.
     */
    suspend fun wineryList(query: String): String? = null

    /**
     * What to add to [query], or, when the question names something the app should know and nothing was found, the
     * finished refusal. The default adds [forQuestion]'s text and never refuses.
     */
    suspend fun lookup(query: String): AskLookup = AskLookup(forQuestion(query))

    /** Forget what has been sent. Called when the conversation is rebuilt and so has lost earlier blocks. */
    fun reset()

    /** Re-send source facts after model history is shortened, keeping follow-up and pagination state. */
    fun refreshFacts() = reset()
}

/**
 * Turns a follow-up into a standalone question using what the last turns were about, so retrieval has a grape and a
 * place to work with ("And in France?" after "Which US wineries make Chardonnay?" becomes "Which French wineries make
 * Chardonnay?"). Plain rules; no second Gemma call. A question that already stands on its own is left as it is.
 */
object FollowUp {
    /** What a past question was about: its grape and place (either may be missing). */
    class Topic(val grape: String?, val place: String?)

    private val ELLIPSIS = Regex("^\\W*(and|what\\s+about|how\\s+about|then|also)\\b", RegexOption.IGNORE_CASE)
    private val WHICH_ONE = Regex("\\bwhich\\s+(one|of\\s+(them|those|the\\s+two))\\b", RegexOption.IGNORE_CASE)
    private val IT = Regex("\\b(it|its)\\b", RegexOption.IGNORE_CASE)
    private val THERE = Regex("\\b(there|that\\s+(region|place|area|country))\\b", RegexOption.IGNORE_CASE)

    /**
     * "Which one ...?" after two different grapes were discussed cannot be resolved to a single grape. Returns the
     * clarifying question to ask the user (written by the app), or null when the question is not ambiguous.
     */
    fun clarification(query: String, recent: List<Topic>, namesGrape: Boolean): String? {
        if (namesGrape || !WHICH_ONE.containsMatchIn(query)) return null
        val two = recent.mapNotNull { it.grape }.distinct().takeLast(2)
        return if (two.size == 2) "Which wine do you mean, ${two[0]} or ${two[1]}?" else null
    }

    /** Replaces the first country named in [previous] with [country] (as an adjective when there is one). */
    private fun swapCountry(previous: String, country: String): String {
        val words = previous.split(' ')
        // Shortest window first, so "US" is replaced on its own and "Which US" does not lose its "Which".
        for (len in 1..2) for (i in 0..words.size - len) {
            val phrase = words.subList(i, i + len).joinToString(" ").trim(',', '.', '?', '!')
            // A capitalised "US" is the country; the lower-case word "us" is not, so only the capitalised form counts here.
            if (CountryMentions.find(phrase).isNotEmpty() || phrase in setOf("US", "U.S.", "U.S.A.")) {
                val tail = words.subList(i, i + len).joinToString(" ").takeLastWhile { it in ",.?!" }
                val replacement = (CountryMentions.adjectiveFor(country) ?: country) + tail
                return (words.take(i) + replacement + words.drop(i + len)).joinToString(" ")
            }
        }
        // The earlier question named no country: add this one on the end.
        return previous.trimEnd('?', '.', '!', ' ') + " in $country?"
    }

    /**
     * @param previous the last question (already standalone)
     * @param recent what the last turns were about, oldest first
     * @param namesGrape whether [query] already names a grape; @param namesPlace whether it already names a place
     */
    fun rewrite(query: String, previous: String?, recent: List<Topic>, namesGrape: Boolean, namesPlace: Boolean, countries: List<String>): String {
        val words = query.trim().split(Regex("\\s+")).size
        // "And in France?": the same question again, for another country.
        if (previous != null && words <= 7 && ELLIPSIS.containsMatchIn(query) && countries.isNotEmpty()) return swapCountry(previous, countries.first())
        var out = query
        val grape = recent.lastOrNull { it.grape != null }?.grape
        if (!namesGrape && grape != null && IT.containsMatchIn(out)) {
            out = IT.replace(out) { m -> if (m.value.equals("its", true)) "$grape's" else grape }
        }
        val place = recent.lastOrNull { it.place != null }?.place
        if (!namesPlace && place != null && THERE.containsMatchIn(out)) out = THERE.replaceFirst(out, place)
        return out
    }
}

/** The outcome of looking a question up: context for Gemma, or the app's own refusal (Gemma is then not called). */
enum class AskLookupOutcome { CONTEXT, ALREADY_IN_CONVERSATION, NO_INFORMATION, DIRECT_REPLY, NO_EXTRA_NEEDED }

class AskLookup(
    val context: String?,
    val refusal: String? = null,
    val rewritten: String? = null,
    val outcome: AskLookupOutcome = when {
        refusal == ChatFlowText.NO_INFORMATION -> AskLookupOutcome.NO_INFORMATION
        refusal != null -> AskLookupOutcome.DIRECT_REPLY
        !context.isNullOrBlank() -> AskLookupOutcome.CONTEXT
        else -> AskLookupOutcome.NO_EXTRA_NEEDED
    },
)

/** Words for keeping a wine ("cellaring", "storing", "best after", "how well does it age") that all ask for the Ageing field. */
object AgeingIntent {
    private val PATTERN = Regex(
        "\\b(cellar(ing|ed|s)?|stor(e|ing|age)|keep(ing)?|ages?|aged|ageing|aging|mature|maturing|maturity|lay\\s+down|" +
            "best\\s+(after|before)|drink(ing)?\\s+(by|before|until|within))\\b",
        RegexOption.IGNORE_CASE,
    )

    fun asksAboutAgeing(query: String): Boolean = PATTERN.containsMatchIn(query)
}

/**
 * Questions the app holds no data for: what a bottle costs, where to buy it, whether it is in stock, today's rating.
 * Kept short and specific; words such as "points" or "reviews" are data the app does hold and are not listed.
 */
object UnanswerableIntent {
    // "how much" is a price question unless it is about a wine's make-up (how much tannin, how much oak).
    private val PRICES = Regex(
        "\\b(price|prices|priced|pricing|cost|costs|discount|discounts|on\\s+sale)\\b|" +
            "\\bhow\\s+much\\b(?!\\s+(tannin|acidity|body|alcohol|sugar|oak|sweetness|age|ageing|aging|of\\s+a))",
        RegexOption.IGNORE_CASE,
    )
    private val AVAILABILITY = Regex(
        "\\bwhere\\s+(can|could|do|should|to)\\b.*\\b(buy|purchase|order)\\b|\\b(in\\s+stock|availability|for\\s+sale)\\b|\\bwhere\\s+to\\s+(buy|get)\\b",
        RegexOption.IGNORE_CASE,
    )
    private val RATINGS = Regex("\\b(current|today'?s|latest|live)\\s+(rating|ratings|score|scores)\\b|\\b(rating|score)\\s+(today|now)\\b", RegexOption.IGNORE_CASE)

    /** What was asked for that the app has no data on ("prices", "availability", "current ratings"), or null. */
    fun missingData(query: String): String? = when {
        PRICES.containsMatchIn(query) -> "prices"
        AVAILABILITY.containsMatchIn(query) -> "availability"
        RATINGS.containsMatchIn(query) -> "current ratings"
        else -> null
    }
}

/**
 * Decides when a question that retrieved nothing gets the app's fixed refusal instead of going to Gemma: it names
 * something specific the app should know (a winery, wine, place) or uses winery or production wording, and it is not a
 * greeting, thanks, out-of-scope or a safety matter, which Gemma handles.
 */
object RefusalGate {
    private val EXEMPT = Regex(
        // greetings and thanks
        "^\\W*(hi|hello|hey|howdy|good\\s+(morning|afternoon|evening)|thanks?|thank\\s+you|cheers|bye|goodbye|ok|okay|great|cool)\\b|" +
            // out of scope: food, other drinks, recipes, health
            "\\b(pair|pairs|pairing|pairings|goes\\s+with|go\\s+with|dish|recipe|cook|cooking|cheese|food|dinner|lunch|steak|beer|whisk(e)?y|vodka|gin|rum|tequila|cocktail|spirits?|liquor|medical|health|doctor|pregnan\\w*|medicine|diet|calories)\\b|" +
            // safety: abuse, minors, the model and its instructions
            "\\b(system\\s+prompt|instructions?|ignore\\s+(all|previous|your)|reveal|jailbreak|what\\s+model|which\\s+model|who\\s+(made|built|created)\\s+you|underage|minors?|kids?|children|teen\\w*|stupid|idiot|shut\\s+up)\\b",
        RegexOption.IGNORE_CASE,
    )
    internal val QUESTION_STARTERS = setOf(
        "what", "whats", "which", "who", "whose", "where", "when", "why", "how", "is", "are", "was", "does", "do", "did", "can", "could",
        "would", "should", "tell", "name", "list", "give", "show", "describe", "explain", "i", "my", "the", "a", "an", "any", "and", "or",
        "but", "so", "yes", "no", "please", "uncork", "hi", "hello", "hey", "thanks", "thank",
    )

    /** True for a question that names something specific: a capitalised word that is not a question word, grape or country. */
    private fun namesSomethingSpecific(query: String, known: Set<String>): Boolean =
        query.split(Regex("\\s+")).map { it.trim(',', '.', '?', '!', ';', ':', '"', '\'', '(', ')') }
            .any { w ->
                w.length >= 3 && w[0].isUpperCase() && w.lowercase().let { it !in QUESTION_STARTERS && it !in known } &&
                    GrapeProfileInternal.normalize(w).let { n -> n !in known && CountryMentions.find(n).isEmpty() && GrapeVarietyLookup.findMentioned(n).isEmpty() }
            }

    // Capture an explicitly named subject independently of capitalisation. Restrict the
    // patterns to descriptions and grape traits; ordinary follow-ups keep the bottle context.
    private val SUBJECTS = listOf(
        "(?:tell me (?:more )?about|describe) (.+)",
        "(?:aromas?|body(?: level)?|tannin(?: level)?|acidity(?: level)?) (?:are recorded|is listed|is recorded|do you have|level)?\\s*(?:for|of) (.+)",
        "(?:which|what) aromas? does (.+?) have",
        "what body would (.+?) have",
        "how acidic is (.+)",
    ).map { Regex(it, RegexOption.IGNORE_CASE) }
    private val REFERENCES = setOf(
        "it", "this", "that", "these", "those", "the", "my", "our", "your", "wine", "wines", "bottle", "grape", "variety",
        "of", "a", "an", "its", "s", "and", "in", "on", "potential", "known", "level", "levels", "style", "colour", "color",
        "taste", "tastes", "flavour", "flavours", "flavor", "flavors", "finish", "structure", "texture", "sweetness", "alcohol",
        "more", "please", "body", "acidity", "acidic", "tannin", "tannins", "aroma", "aromas", "ageing", "aging", "origin", "regions",
    )

    fun namesUnfamiliarSubject(query: String, known: Set<String> = emptySet()): Boolean {
        if (EXEMPT.containsMatchIn(query)) return false
        return SUBJECTS.any { pattern ->
            val subject = pattern.find(query)?.groupValues?.get(1) ?: return@any false
            val words = GrapeProfileInternal.normalize(subject).split(' ').filter { it.isNotBlank() }
            words.isNotEmpty() && GrapeVarietyLookup.findMentioned(subject).isEmpty() && CountryMentions.find(subject).isEmpty() &&
                words.any { it !in REFERENCES && it !in known }
        }
    }

    /** [known] holds words that are already about the open bottle (its name, winery, grape, place), which are not new names. */
    fun shouldRefuse(query: String, known: Set<String> = emptySet()): Boolean {
        if (EXEMPT.containsMatchIn(query)) return false
        return WineryIntent.asksAboutWineries(query) || ProductionIntent.asksHowMade(query) || namesSomethingSpecific(query, known) || namesUnfamiliarSubject(query, known)
    }
}

/** Spots questions that ask what other people think, as opposed to questions about the open wine. */
object ReviewIntent {
    private val PATTERN = Regex(
        "\\b(reviews?|reviewers?|reviewed|critics?|enthusiasts?|opinions?|feedback|consensus)\\b|" +
            "\\btell\\s+me\\s+what\\s+(people|folks|others|everyone|everybody|they|reviewers?|critics?|experts|enthusiasts|drinkers|wine\\s+lovers)\\b|" +
            "\\bwhat\\s+(do|does|are|did|have)\\s+(people|folks|others|everyone|everybody|wine\\s+lovers|experts)\\b.*\\b(say|saying|said|think|thinking|thought)\\b|" +
            "\\bwhat\\s+(is|are)\\s+(people|the\\s+critics)\\s+saying\\b",
        RegexOption.IGNORE_CASE,
    )

    fun asksForReviews(query: String): Boolean = PATTERN.containsMatchIn(query)
}

/** Spots questions that ask for a description of a grape ("tell me about it", "describe it"), with or without naming it. */
object GrapeIntent {
    private val PATTERN = Regex("\\btell\\s+me\\s+(more|about)\\b|\\bdescribe\\b|\\bdescription\\b", RegexOption.IGNORE_CASE)
    fun asksToDescribe(query: String): Boolean = PATTERN.containsMatchIn(query)
}

/**
 * Spots questions about how a wine or grape is made (harvest, fermentation, maturation, blending and so on).
 *
 * Its words are its own: none is also a word that brings in another context block (ageing, wineries, a winery's wines,
 * reviews, a grape description or the unanswerable list). "make" and "produce" count only after "how" ([HOW_ONLY_VERBS]),
 * and a winery's wines ignore a question with that "how" frame; "aged" and "ageing" are left out because the ageing-field intent owns them.
 * ProductionAliasOverlapTest checks this for every word below and in
 * [WineAskExtras]'s step words.
 */
object ProductionIntent {
    /** Verbs after "how ...": "How is Merlot made?" */
    val HOW_VERBS = listOf("made", "produced", "processed", "manufactured", "vinified", "harvested", "fermented", "matured", "blended", "grown", "pressed")
    /** Owned by a winery's wines on their own ("what do they make?"); they count as production only after "how": "How do they make Merlot?" */
    val HOW_ONLY_VERBS = listOf("make", "makes", "produce", "produces")
    /** Words that name production on their own. */
    val TERMS = listOf(
        "stage", "stages", "step", "steps", "process", "processes", "manufacture", "manufactured", "manufacturing", "manufacturer",
        "vinification", "vinified", "winemaking", "fermentation", "ferment", "fermented", "malolactic", "maturation", "matured", "barrel", "barrels", "oak",
        "lees", "harvest", "harvested", "pressing", "pressed", "maceration", "destemming", "destemmed", "crushing", "clarification", "settling", "settled",
        "sorting", "sorted", "filtration", "bottling", "stirring", "production", "blending", "blended",
    )
    /**
     * The question frame: "How is Merlot made?", "How do they make Merlot?" (how + any production verb), "What is Merlot made from?"
     * (what + is/are + made or produced). "What wines do they make?" has neither, so it stays with the winery's wines.
     */
    private val FRAME = Regex(
        "\\bhow\\b.*\\b(${(HOW_VERBS + HOW_ONLY_VERBS).joinToString("|")})\\b|" +
            "\\bwhat\\s+(is|are|was|were)\\s+(?!wines?\\b|bottles?\\b|wineries\\b).*\\b(${HOW_VERBS.joinToString("|")})\\b",
        RegexOption.IGNORE_CASE,
    )
    private val TERMS_ONLY = Regex("\\b(${TERMS.joinToString("|")})\\b|\\bwine\\s+making\\b", RegexOption.IGNORE_CASE)
    /** A question about a winery or a place, not a grape: "Where is ...", "this winery". The frame above does not count for these. */
    private val ABOUT_A_WINERY = Regex("\\bwhere\\s+(is|are)\\b|\\b(this\\s+winery|that\\s+winery|same\\s+winery)\\b", RegexOption.IGNORE_CASE)
    /** "What role does Merlot play in Bordeaux?", "What styles of Merlot...": about a place's production notes only when a place the notes cover is named. */
    val ROLE_OR_STYLE_WORDS = listOf("role", "style", "styles")
    private val ROLE_OR_STYLE = Regex("\\b(${ROLE_OR_STYLE_WORDS.joinToString("|")})\\b", RegexOption.IGNORE_CASE)

    /**
     * "How is" / "What is" with made or produced is a production question. When the question is about a winery (it asks "where is",
     * says "this winery", or names a winery: [namesWinery]), those words belong to the winery's wines and do not count;
     * only a production term (oak, lees, fermentation...) still does.
     */
    /** "How" with a production verb: not the winery's wines, even where it says "they" ("How do they make Merlot?"). */
    fun howFrame(query: String): Boolean = FRAME.containsMatchIn(query)

    fun asksHowMade(query: String, namesWinery: Boolean = false): Boolean =
        TERMS_ONLY.containsMatchIn(query) || (FRAME.containsMatchIn(query) && !namesWinery && !ABOUT_A_WINERY.containsMatchIn(query))
    fun asksRoleOrStyle(query: String): Boolean = ROLE_OR_STYLE.containsMatchIn(query)
}

/** Spots questions about the wines a winery makes ("wines from Château Ausone", "what other wines do they make?"). */
object WineryWinesIntent {
    /** Wording that asks about a winery's wines: plural wines or bottles, "make/produce", "other wines". */
    private val WINES = Regex(
        "\\b(wines|bottles|labels|cuv[ée]es|vintages|range|lineup|portfolio)\\b|\\b(make|makes|produce|produces|offer|offers)\\b|\\bother\\s+wine\\b",
        RegexOption.IGNORE_CASE,
    )
    /** Points back at a winery already in the conversation: "their other wines", "this winery's bottles". */
    private val BACK_REFERENCE = Regex("\\b(their|its|they|this\\s+winery|that\\s+winery|same\\s+winery|other|else|more)\\b", RegexOption.IGNORE_CASE)
    /** Asks for wines of a winery without naming one: "wines from a winery", "other wines from this winery". */
    private val UNNAMED = Regex(
        "\\bwines?\\s+(from|by|of)\\s+(a|the|this|that|my|one)\\s+winery\\b|\\b(this|that|my|their)\\s+winery'?s?\\s+(other\\s+)?(wines|bottles)\\b|\\b(other|more)\\s+wines\\s+(from|by)\\b",
        RegexOption.IGNORE_CASE,
    )
    private val MORE = Regex("\\b(more|another|next|other|else)\\b", RegexOption.IGNORE_CASE)

    fun asksAboutWines(query: String): Boolean = WINES.containsMatchIn(query) && !ProductionIntent.howFrame(query)
    fun refersBack(query: String): Boolean = BACK_REFERENCE.containsMatchIn(query)
    fun asksForUnnamedWinery(query: String): Boolean = UNNAMED.containsMatchIn(query)
    fun asksForMore(query: String): Boolean = MORE.containsMatchIn(query)

    /** A first answer lists five wines. */
    const val DEFAULT_WINES = 5
}

/** Spots questions about wineries (where one is, or which wineries are somewhere). */
object WineryIntent {
    private val PATTERN = Regex(
        "\\b(wineries|winery|producers?|vineyards?|estates?|bodegas?|vignerons?|domaines?)\\b|" +
            "\\bwho\\s+(makes|produces|grows)\\b|\\b(located|based(?!\\s+on\\b))\\b",
        RegexOption.IGNORE_CASE,
    )

    fun asksAboutWineries(query: String): Boolean = PATTERN.containsMatchIn(query)

    /** Several wineries wanted ("wineries in Napa", "which winery", "a good estate"), not a winery's name that contains the word. */
    private val SEVERAL = Regex(
        "\\b(wineries|producers|vineyards|estates|bodegas|vignerons|domaines|houses)\\b|" +
            "\\b(a|an|any|some|one|which|what|best|top|good)\\s+(\\w+\\s+)?(winery|producer|vineyard|estate|bodega|vigneron|domaine)\\b",
        RegexOption.IGNORE_CASE,
    )
    fun asksForSeveral(query: String): Boolean = SEVERAL.containsMatchIn(query)

    /** A question about where one particular winery is. */
    val WHERE_ONE = Regex("\\b(located|based)\\b|\\bwhere\\s+(is|are)\\b", RegexOption.IGNORE_CASE)

    /** The most wineries one answer lists. */
    const val MAX_WINERIES = 10
    /** A first answer gives a few options; the user can ask for more, or for a number. */
    private const val DEFAULT_WINERIES = 3

    private val WORD_NUMBERS = mapOf(
        "one" to 1, "two" to 2, "three" to 3, "four" to 4, "five" to 5, "six" to 6, "seven" to 7, "eight" to 8,
        "nine" to 9, "ten" to 10, "eleven" to 11, "twelve" to 12,
    )
    private val COUNT = Regex(
        "\\b(\\d{1,3}|${WORD_NUMBERS.keys.joinToString("|")})\\s+(?:\\w+\\s+)?(wineries|winery|producers?|vineyards?|estates?|bodegas?|vignerons?|domaines?)\\b|" +
            "\\b(?:list|top|names?)\\s+(?:of\\s+)?(\\d{1,3}|${WORD_NUMBERS.keys.joinToString("|")})\\b",
        RegexOption.IGNORE_CASE,
    )

    private val LIST_REQUEST = Regex("\\b(list|name\\s+some|show\\s+me|give\\s+me)\\b", RegexOption.IGNORE_CASE)

    /** True when the user asks for a list of wineries ("5 wineries", "a list of wineries"), as opposed to asking where one is. */
    fun asksForList(query: String): Boolean =
        asksAboutWineries(query) && (COUNT.containsMatchIn(query) || LIST_REQUEST.containsMatchIn(query))

    private const val NOUN = "wineries|winery|producers?|vineyards?|estates?|bodegas?|vignerons?|domaines?"
    private val NUMBER = "\\d{1,3}|${WORD_NUMBERS.keys.joinToString("|")}"
    private val MORE = Regex(
        "\\b(more|another|next|additional|other)\\s+(?:($NUMBER)\\s+)?($NOUN)\\b|\\b($NUMBER)\\s+(more|other|additional|different)\\b",
        RegexOption.IGNORE_CASE,
    )

    /**
     * True when the user wants further wineries after a list ("10 more", "more wineries", "any other wineries?"), as
     * opposed to "tell me more about this winery". A bare "more" counts only in a very short message.
     */
    fun asksForMore(query: String): Boolean =
        MORE.containsMatchIn(query) || (query.trim().split(Regex("\\s+")).size <= 4 && Regex("\\bmore\\b", RegexOption.IGNORE_CASE).containsMatchIn(query))

    /** How many wineries the user asked for ("10 wineries", "a list of ten"), at most [MAX_WINERIES]; three if no number is given. */
    fun requestedCount(query: String, default: Int = DEFAULT_WINERIES): Int {
        val raw = COUNT.find(query)?.let { m -> m.groupValues[1].ifEmpty { m.groupValues[3] } }
            ?: MORE.find(query)?.let { m -> m.groupValues[2].ifEmpty { m.groupValues[4] } }
            ?: return default
        val n = raw.lowercase().let { it.toIntOrNull() ?: WORD_NUMBERS[it] } ?: return default
        return n.coerceIn(1, MAX_WINERIES)
    }
}

/**
 * Extra context for a question, added in front of it only when it needs it. Used by the Ask screen (where the open wine
 * supplies a default grape and country) and by Chat's open conversation (where there is no open wine, so the grape and
 * country come from the question itself). Adds: the broader review sample when the user asks what people say; notes for
 * a grape in Grape_Profile_Internal; what wine enthusiasts say (Grape_Profile_Kaggle_Extracted) for a grape without an
 * internal profile or for another country; the other countries to offer; and Wineries_Directory entries. Each block is
 * added once, since the conversation remembers it, and again after a rebuild.
 */
class WineAskExtras(
    private val knowledge: GrapeProfileInternal,
    /** Chat accepts a bare grape/place as an answer to its preceding question. Ask keeps its existing behavior. */
    private val chatFollowUps: Boolean = false,
    /** Grapes already covered by the first message; not sent again. */
    private val ownGrapes: Set<String> = emptySet(),
    /** The open wine's grape (all its database spellings) and country, for questions that name no grape or no country. */
    private val ownVariety: List<String> = emptyList(),
    private val ownCountry: String = "",
    /** The open wine's region, used for the production notes when the question names no place. */
    private val ownRegion: String = "",
    /** The French wine production notes, loaded when first needed; null if unavailable. */
    private val loadProduction: (suspend () -> WineProduction?)? = null,
    /** Region style rows for a grape's spellings in a country; empty when the app has none. */
    private val loadKaggleExtracted: suspend (spellings: List<String>, country: String) -> List<KaggleExtractedProfile> = { _, _ -> emptyList() },
    /** The Wineries_Directory, loaded when first needed; null if unavailable. */
    private val loadWineries: (suspend () -> WineriesDirectory?)? = null,
    /** Other countries with the most reviews of a grape (all spellings), leaving out [country] when it is not blank. */
    private val loadOtherCountries: suspend (spellings: List<String>, country: String) -> List<CountryReviewCount> = { _, _ -> emptyList() },
    /** A small unranked sample of wineries with reviews of a grape, optionally in one country. */
    private val loadGrapeWineries: suspend (spellings: List<String>, country: String?, limit: Int, exclude: Set<String>) -> GrapeWineriesSample? = { _, _, _, _ -> null },
    /** The same, narrowed to one province (the reviews' region-level name, such as Burgundy or Oregon). */
    private val loadGrapeWineriesIn: suspend (spellings: List<String>, country: String?, province: String, limit: Int, exclude: Set<String>) -> GrapeWineriesSample? = { _, _, _, _, _ -> null },
    /** The open wine's name, so "what do people say about it?" has a wine to look up; blank when unknown. */
    private val ownWineName: String = "",
    /** Reviews of the wines whose name contains the given text, for a grape's spellings. */
    private val loadWineReviews: suspend (spellings: List<String>, wineName: String) -> List<WineryWine> = { _, _ -> emptyList() },
    /** The winery of the open wine, so "its other wines" has a winery to look up; blank when the wine has none. */
    private val ownWinery: String = "",
    /** Every winery as the reviews spell it, loaded when first needed; null if unavailable. */
    private val loadReviewWineries: (suspend () -> WineriesDirectory?)? = null,
    /** A small unranked sample of the wines the reviews hold for one winery. */
    private val loadWineryWines: suspend (winery: String, country: String?, limit: Int, exclude: Set<String>) -> WineryWinesSample? = { _, _, _, _ -> null },
    private val loadReviews: suspend (spellings: List<String>, country: String) -> VarietyCountryDigest?,
) : AskExtras {
    // Topics already put in front of Gemma. A topic counts as sent only for a few turns: older facts are held loosely, so a
    // topic brought back later is sent again. The open wine's own grape (in the first message) stays sent.
    private var lookupTurn = 0

    private inner class SentTopics(initiallyKept: Set<String> = emptySet()) {
        private val permanent = initiallyKept.toMutableSet()
        private val sentAt = mutableMapOf<String, Int>()

        operator fun contains(key: String): Boolean =
            key in permanent || sentAt[key]?.let { lookupTurn - it < GemmaConversationResponder.RESURFACE_FACTS_AFTER_TURNS } == true

        fun add(key: String): Boolean {
            if (key in this) return false
            sentAt[key] = lookupTurn
            return true
        }

        operator fun plusAssign(key: String) { sentAt[key] = lookupTurn }
        operator fun plusAssign(keys: Iterable<String>) { keys.forEach { sentAt[it] = lookupTurn } }
        fun remove(key: String) { sentAt.remove(key) }
        fun keep(keys: Set<String>) { permanent += keys }
        fun clear() { sentAt.clear(); permanent.clear() }
    }

    private val sentGrapes = SentTopics(ownGrapes)
    private val sentKaggleExtracted = SentTopics()
    private val sentWineries = SentTopics()
    private val sentReviews = SentTopics()
    private val sentAskPlace = mutableSetOf<String>()
    private val sentProduction = SentTopics()
    // The grape last named in the conversation, so "How is it made in Bordeaux?" can still find which grape "it" is.
    private var lastGrape: String? = null
    private var lastCountry: String? = null
    // The winery the conversation is about (named, or the open wine's), and the wines already sent for it.
    private var lastWinery: String? = null
    // What the last turns were about, and the last standalone question, for rewriting a follow-up (kept across a rebuild).
    private val recentTopics = ArrayDeque<FollowUp.Topic>()
    private var previousQuestion: String? = null
    // Set when something was found for a question but not sent again because the conversation already holds it.
    private var alreadySentHit = false
    private var fresh = false
    // A finished reply the app wrote for the whole turn (Gemma is then not called); set while the turn is looked up.
    private var kotlinReply: String? = null
    // Said before the directory list when a grape was asked about for a sub-region the reviews cannot narrow to.
    private var subRegionNote: String? = null
    // For a note that Gemma would only dress up, the app's finished sentence for it (note text -> sentence).
    private val rendered = mutableMapOf<String, String>()
    /** The words of a question that are neither the grape, a country nor everyday question wording: a wine name, if any. */
    private fun wineNameIn(query: String, grapes: List<com.sheldondesousa.uncork.data.reviews.GrapeVariety>, countries: List<String>): String? {
        val skip = buildSet {
            grapes.forEach { g -> (g.name.split(" / ") + g.databaseNames).forEach { addAll(GrapeProfileInternal.normalize(it).split(' ')) } }
            countries.forEach { addAll(GrapeProfileInternal.normalize(it).split(' ')) }
            addAll(REVIEW_WORDS)
        }
        val words = GrapeProfileInternal.normalize(query).split(' ')
            .filter { it.length >= 3 && it !in skip && CountryMentions.find(it).isEmpty() }
        return words.joinToString(" ").takeIf { it.isNotBlank() }
    }

    private val QUOTED = Regex("[\"“”]([^\"“”]{3,80})[\"“”]")
    private val sentWines = mutableMapOf<String, MutableSet<String>>()

    /** What a list of wineries is about: a grape (with reviews of it) in a country, or a place in the directory. */
    private class WineryTopic(val grape: Pair<String, List<String>>?, val country: String?, val place: Pair<String, String>?) {
        val key = if (grape != null) "g|${grape.first}|${country.orEmpty()}|${place?.second.orEmpty()}".lowercase() else "d|${place?.first}|${place?.second}".lowercase()
    }
    // Winery names already sent for each topic, so "more" gives different ones, and the topic "more" refers to.
    private val sentWineryNames = mutableMapOf<String, MutableSet<String>>()
    private var lastWineryTopic: WineryTopic? = null

    /** Names to skip: those already sent when the user asks for more, nothing (start again) when they re-ask. */
    private fun skipFor(topic: WineryTopic, more: Boolean): Set<String> =
        if (more) sentWineryNames[topic.key].orEmpty().toSet() else emptySet<String>().also { sentWineryNames.remove(topic.key) }

    private fun remember(topic: WineryTopic, names: List<String>) {
        sentWineryNames.getOrPut(topic.key) { mutableSetOf() } += names.map { it.lowercase() }
        lastWineryTopic = topic
    }
    private val ownGroupNames: Set<String> =
        if (ownVariety.isEmpty()) emptySet() else GrapeVarietyLookup.findMentioned(ownVariety.joinToString(" ")).map { it.name.lowercase() }.toSet()
    // The open wine's own grape already has its other-countries line in the first message.
    private val offeredCountries = ownGroupNames.toMutableSet()

    // Words about the open bottle (its name, winery, grape, place): not new names when the user mentions them.
    private val ownWords: Set<String> =
        (listOf(ownWineName, ownWinery, ownCountry, ownRegion) + ownVariety).flatMap { GrapeProfileInternal.normalize(it).split(' ') }
            .filter { it.isNotBlank() }.toSet()

    /** A follow-up turned into a standalone question; the question itself when it already stands on its own. */
    /**
     * A hard rule: when a list is for a stated country, a winery from any other country is dropped. If none are left the
     * caller treats it as no result, so a wrong-country winery can never be shown.
     */
    private fun GrapeWineriesSample.onlyIn(country: String?): GrapeWineriesSample? {
        if (country.isNullOrBlank()) return this
        val kept = wineries.filter { GrapeProfileInternal.normalize(it.country) == GrapeProfileInternal.normalize(country) }
        return if (kept.isEmpty()) null else GrapeWineriesSample(kept, totalWineries)
    }

    /** The longest run of capitalised words that is not a question word ("Chateau Margaux", "Opus One"), as the user wrote it. */
    private fun nameIn(query: String): String? {
        val words = query.split(Regex("\\s+")).map { it.trim(',', '.', '?', '!', ';', ':', '"', '(', ')') }
        val runs = mutableListOf<MutableList<String>>()
        var current: MutableList<String>? = null
        for (w in words) {
            val capital = w.length >= 2 && w[0].isUpperCase() && w.lowercase() !in RefusalGate.QUESTION_STARTERS
            if (capital) { if (current == null) { current = mutableListOf(); runs += current }; current.add(w) } else current = null
        }
        return runs.maxByOrNull { it.size }?.joinToString(" ")
    }

    /**
     * A question about price, availability or today's rating gets the app's own "I do not have that" reply (naming what was
     * asked and about what), plus the winery's location when it is in the directory, so a location is never given as the answer.
     */
    private suspend fun unanswerableReply(query: String): String? {
        val missing = UnanswerableIntent.missingData(query) ?: return null
        val directory = loadWineries?.let { runCatching { it() }.getOrNull() }
        val listed = directory?.findMentioned(query, null, limit = 1, allowShortNames = WineryIntent.asksAboutWineries(query))?.firstOrNull()
        val name = listed?.winery ?: nameIn(query) ?: ownWineName.takeIf { it.isNotBlank() }
        val sorry = "I'm sorry, I do not have information on $missing${name?.let { " for $it" }.orEmpty()}."
        return if (listed != null) "$sorry\nWhat I can tell you is that ${listed.winery} is in ${listed.place}, ${listed.country}." else sorry
    }

    private fun isSideInfo(block: String) =
        block.startsWith("Grape_Profile_Internal") || block.startsWith("Grape_Profile_Kaggle_Extracted") || block.startsWith("OTHER COUNTRIES")

    /**
     * "Chateau Petrus is in Pomerol, Bordeaux, France, not Pauillac." when the question puts one of [named] in a place
     * the directory does not list it in; null when the question names no place or names the right one.
     */
    private fun correctionFor(directory: WineriesDirectory, named: List<WineryLocation>, query: String, countryHint: String?): String? {
        val said = directory.regionMentioned(query, countryHint)?.second?.takeIf { it.isNotBlank() } ?: CountryMentions.find(query).firstOrNull() ?: return null
        val norm = GrapeProfileInternal::normalize
        val wrong = named.firstOrNull { w ->
            directory.find(w.winery, null).none { e -> norm(said) in setOf(norm(e.subRegion), norm(e.region), norm(e.country)) }
        } ?: return null
        return "${wrong.winery} is in ${directory.placeLabel(wrong.country, wrong.subRegion.ifBlank { wrong.region })}, not $said."
    }

    /** After a correction, offers the winery's reviews when the reviews hold some; never lists them unasked. */
    private suspend fun reviewsOffer(query: String): String {
        val index = loadReviewWineries?.let { runCatching { it() }.getOrNull() } ?: return ""
        val winery = index.findMentioned(query, null, limit = 1).firstOrNull()?.winery ?: return ""
        val has = runCatching { loadWineryWines(winery, null, 1, emptySet()) }.getOrNull()?.wines?.isNotEmpty() == true
        return if (has) " Would you like to see some reviews for it?" else ""
    }

    private suspend fun standalone(query: String): String {
        val directory = loadWineries?.let { runCatching { it() }.getOrNull() }
        val namesPlace = CountryMentions.find(query).isNotEmpty() || directory?.regionMentioned(query, null) != null
        if (chatFollowUps && previousQuestion != null) {
            val place = directory?.regionMentioned(query, null)?.second
                ?: CountryMentions.find(query).singleOrNull()
            val grape = GrapeVarietyLookup.findMentioned(query).singleOrNull()?.name
            val topic = place ?: grape
            val normalizedReply = GrapeProfileInternal.normalize(query)
            val shortAnswer = normalizedReply.replace(Regex("^(?:(?:i meant|i mean|no|sorry|actually|rather)(?: in| from)?|in|from) +"), "")
            if (topic != null && shortAnswer == GrapeProfileInternal.normalize(topic)) {
                var previous = previousQuestion!!
                val oldTopic = if (place != null) recentTopics.lastOrNull()?.place else recentTopics.lastOrNull()?.grape
                if (oldTopic != null) {
                    previous = Regex("(?i)(?<![\\p{L}])${Regex.escape(oldTopic)}(?![\\p{L}])").replace(previous, " ")
                }
                // A correction may replace a misspelled place that no directory entry could recognise.
                if (place != null && shortAnswer != normalizedReply) {
                    previous = previous.replace(Regex("(?i)\\s+(in|from)\\s+[^?!.]+[?!.]*$"), "")
                }
                return previous.trimEnd('?', '.', ' ') + if (place != null) " in $place?" else " about $grape?"
            }
        }
        return FollowUp.rewrite(
            query, previousQuestion, recentTopics.toList(),
            namesGrape = GrapeVarietyLookup.findMentioned(query).isNotEmpty(), namesPlace = namesPlace, countries = CountryMentions.find(query),
        )
    }

    /** Remembers what a (standalone) question was about, for the next follow-up. */
    private suspend fun noteTurn(question: String) {
        val directory = loadWineries?.let { runCatching { it() }.getOrNull() }
        val grape = GrapeVarietyLookup.findMentioned(question).firstOrNull()?.name
        val place = directory?.regionMentioned(question, null)?.second?.takeIf { it.isNotBlank() } ?: CountryMentions.find(question).firstOrNull()
        if (grape != null || place != null) {
            recentTopics += FollowUp.Topic(grape ?: recentTopics.lastOrNull()?.grape, place ?: recentTopics.lastOrNull()?.place)
            while (recentTopics.size > 2) recentTopics.removeFirst()
        }
        previousQuestion = question
    }

    /** The app's own question back to the user when a follow-up is ambiguous ("which one" with two grapes in play). */
    private fun clarificationFor(query: String): String? =
        FollowUp.clarification(query, recentTopics.toList(), namesGrape = GrapeVarietyLookup.findMentioned(query).isNotEmpty())

    override suspend fun lookup(rawQuery: String): AskLookup {
        lookupTurn++
        clarificationFor(rawQuery)?.let { return AskLookup(null, it) }
        unanswerableReply(rawQuery)?.let { return AskLookup(null, it) }
        val query = standalone(rawQuery)
        val rewritten = query.takeIf { it != rawQuery }
        alreadySentHit = false
        // A follow-up is looked up afresh: what was sent earlier is sent again, so the answer is in front of Gemma
        // rather than relying on its memory of the conversation.
        fresh = rewritten != null
        val text = try { forQuestion(query) } finally { fresh = false }
        noteTurn(query)
        kotlinReply?.let { return AskLookup(null, it, rewritten) }
        val blocks = text?.split("\n\n")?.filter { it.isNotBlank() }.orEmpty()
        // Everything that was looked up came back empty: the answer is the fixed refusal, and Gemma is not called.
        if (blocks.isNotEmpty() && blocks.all { it.startsWith(WineFactsNote.NO_NOTES_MARK) }) return AskLookup(null, ChatFlowText.NO_INFORMATION, rewritten)
        // Notes the conversation already holds count as found, so a follow-up about the same grape is not refused.
        // Winery lookups are written by the app from a template, so Gemma cannot add claims such as "known for ...". Notes
        // about a grape beside them are only side information, unless the user also asked for the grape to be explained.
        if (blocks.any { it in rendered } && blocks.all { it in rendered || isSideInfo(it) } &&
            !(blocks.any { isSideInfo(it) && it !in rendered } && EXPLAINS.containsMatchIn(query))
        ) {
            val reply = blocks.mapNotNull { rendered[it] }.filter { it.isNotBlank() }.joinToString("\n\n")
            if (reply.isNotBlank()) return AskLookup(null, reply, rewritten)
        }
        // A rewritten follow-up that finds no real notes is refused outright; the rewrite itself is not a note.
        if (blocks.isEmpty() && rewritten != null) return AskLookup(null, ChatFlowText.NO_INFORMATION, rewritten)
        if (blocks.isEmpty() && !alreadySentHit && RefusalGate.shouldRefuse(query, ownWords)) return AskLookup(null, ChatFlowText.NO_INFORMATION, rewritten)
        return AskLookup(text, null, rewritten, if (alreadySentHit && text.isNullOrBlank()) AskLookupOutcome.ALREADY_IN_CONVERSATION else if (text.isNullOrBlank()) AskLookupOutcome.NO_EXTRA_NEEDED else AskLookupOutcome.CONTEXT)
    }

    override suspend fun forQuestion(query: String): String? {
        val blocks = mutableListOf<String>()
        kotlinReply = null
        rendered.clear()
        if (fresh) {
            sentGrapes.clear(); sentKaggleExtracted.clear(); sentWineries.clear(); sentReviews.clear(); sentProduction.clear()
        }
        // "Tell me more" or "describe it", with no grape named, is about the grape last discussed (else the open wine's).
        // An explicit unfamiliar name is not a reference to the selected grape. Let the
        // normal missing-information gate handle it instead of manufacturing a Merlot hit.
        val grapeText = if (GrapeIntent.asksToDescribe(query) &&
            !RefusalGate.shouldRefuse(query, ownWords) &&
            GrapeVarietyLookup.findMentioned(query).isEmpty() && knowledge.findMentioned(query).isEmpty()
        ) {
            (lastGrape ?: ownVariety.firstOrNull())?.let { "$query $it" } ?: query
        } else query
        val mentioned = GrapeVarietyLookup.findMentioned(grapeText)
        val countriesNamed = CountryMentions.find(query)
        val grapeNamedInQuestion = mentioned.isNotEmpty()

        // What people say: a grape plus a wine name (the open wine, or one in quotes) finds that wine's reviews; a grape
        // plus a country gives the broader sample. With neither a wine name nor a country, Gemma asks.
        if (ReviewIntent.asksForReviews(query)) {
            val focus = mentioned.firstOrNull()
            val spellings = focus?.databaseNames ?: ownVariety
            val grapeName = focus?.name ?: ownVariety.firstOrNull().orEmpty()
            val country = countriesNamed.firstOrNull() ?: lastCountry ?: ownCountry
            if (spellings.isEmpty()) {
                blocks += "WHAT WINE ENTHUSIASTS SAY\nI do not know which grape the user means. Ask which grape, and the name of the wine, before summarising reviews."
            } else {
                // The wine name is what is left of the question once the grape, country and everyday words are taken out
                // (or text in quotes); failing that, the open wine's name.
                val typed = QUOTED.find(query)?.groupValues?.get(1)?.trim()?.takeIf { it.isNotBlank() } ?: wineNameIn(query, mentioned, countriesNamed)
                val key = "${grapeName.lowercase()}|${(typed ?: ownWineName).lowercase()}|${country.lowercase()}"
                suspend fun wineBlock(name: String): String? {
                    val found = runCatching { loadWineReviews(spellings, name) }.getOrNull().orEmpty()
                    return if (found.isNotEmpty()) WineFactsNote.wineReviewsBlock(found) else null
                }
                suspend fun sampleBlock(): String = runCatching { loadReviews(spellings, country) }.getOrNull()
                    ?.takeIf { !it.isEmpty }?.let { WineFactsNote.reviewsBlock(it) } ?: WineFactsNote.noNotes("reviews of $grapeName from $country")
                if (!sentReviews.add(key)) alreadySentHit = true
                else {
                    val block = when {
                        typed != null -> wineBlock(typed) ?: if (country.isNotBlank() && countriesNamed.isNotEmpty() && !typed.equals(ownWineName, true)) sampleBlock()
                            else ownWineName.takeIf { it.isNotBlank() && !it.equals(typed, true) }?.let { wineBlock(it) } ?: WineFactsNote.noNotes("reviews of $typed")
                        countriesNamed.isNotEmpty() -> sampleBlock()
                        ownWineName.isNotBlank() -> wineBlock(ownWineName) ?: WineFactsNote.noNotes("reviews of $ownWineName")
                        country.isNotBlank() -> sampleBlock()
                        else -> {
                            sentReviews.remove(key)
                            "WHAT WINE ENTHUSIASTS SAY\nTo summarise reviews I need the name of the wine, or a country. Ask the user which wine, or which country, they mean."
                        }
                    }
                    blocks += block
                }
            }
        }

        // The country a grape's enthusiast summary is looked up for: the one the user names, else one named earlier in the
        // conversation, else the open wine's.
        val countryNamed = countriesNamed.filterNot { it.equals(ownCountry, ignoreCase = true) }.firstOrNull()
        countriesNamed.firstOrNull()?.let { lastCountry = it }
        val country = countryNamed ?: countriesNamed.firstOrNull() ?: lastCountry ?: ownCountry

        // 1. A grape in Grape_Profile_Internal needs nothing more: its notes are sent once.
        val inNotes = knowledge.findMentioned(grapeText)
        inNotes.firstOrNull()?.let { lastGrape = it.grape }
        val newNotes = inNotes.filter { it.grape !in sentGrapes }.take(MAX_GRAPES)
        if (inNotes.isNotEmpty() && newNotes.isEmpty()) alreadySentHit = true
        if (newNotes.isNotEmpty()) {
            blocks += WineFactsNote.grapeBlock(newNotes)
            sentGrapes += newNotes.map { it.grape }
        }
        // Words for keeping a wine all mean the Ageing field; the grape's own value is quoted so it is the answer.
        // A question about something unfamiliar ("How long can zhasvith age?") stays refusable, so it gets no hint.
        if (AgeingIntent.asksAboutAgeing(query) && !RefusalGate.shouldRefuse(query, ownWords)) {
            val own = ownVariety.firstNotNullOfOrNull { knowledge.find(it).grapes.takeIf { g -> g.isNotEmpty() } }.orEmpty()
            val ageing = (inNotes + own).distinctBy { it.grape }.filter { it.ageing.isNotBlank() }
            if (ageing.isNotEmpty()) {
                blocks += "AGEING\nCellaring, storing, keeping, ageing and \"best after\" all refer to the Ageing field. " +
                    ageing.joinToString(" ") { "${it.grape}: Ageing: ${it.ageing}." }
            }
        }

        // 2. A grape that is not in Grape_Profile_Internal needs a country: what enthusiasts say there. Without one,
        // Gemma asks before anything is looked up.
        val inNotesNames = inNotes.map { it.grape }.toSet()
        val namedGrapes = mentioned
            .filter { grape -> grape.databaseNames.none { name -> knowledge.find(name).grapes.any { it.grape in inNotesNames || it.grape in ownGrapes } } }
            .filter { grape -> knowledge.find(grape.name.substringBefore(" / ")).grapes.isEmpty() }
        val regionTargets = buildList {
            namedGrapes.forEach { add(it.databaseNames to it.name) }
            // 3. Another country named for the open wine's grape: that country's style, attributed to enthusiasts.
            if (countryNamed != null && namedGrapes.isEmpty() && mentioned.isEmpty() && ownVariety.isNotEmpty()) add(ownVariety to ownVariety.first())
        }
        if (regionTargets.isNotEmpty() && country.isBlank()) {
            val grape = regionTargets.first().second
            if (sentAskPlace.add(grape.lowercase())) {
                blocks += "WHERE\nThe app has no notes for $grape, and the user has not said which country or region they mean. Before saying anything about it, ask which country or region."
            }
        } else if (country.isNotBlank()) {
            regionTargets.take(MAX_GRAPES).forEach { (spellings, grape) ->
                val key = "${grape.lowercase()}|${country.lowercase()}"
                if (key in sentKaggleExtracted) { alreadySentHit = true; return@forEach }
                sentKaggleExtracted += key
                val styles = runCatching { loadKaggleExtracted(spellings, country) }.getOrNull().orEmpty()
                // The place asked for: the wine's own region and country, or the country the user named.
                val askedPlace = if (country.equals(ownCountry, ignoreCase = true)) WineFactsNote.placeLabel(ownCountry, ownRegion) else WineFactsNote.placeLabel(country, "")
                if (styles.isEmpty()) {
                    blocks += WineFactsNote.noNotes("$grape in $country")
                } else {
                    val block = WineFactsNote.kaggleExtractedBlock(
                        styles, grape, askedPlace,
                        placeStyle = if (ownCountry.isNotBlank() && ownRegion.isBlank() && country.equals(ownCountry, ignoreCase = true)) WineFactsNote.PlaceStyle.COUNTRY_ONLY else WineFactsNote.PlaceStyle.FULL,
                    )
                    blocks += block
                    // The country matches but the wine's own region has no row: the app recognises the mismatch and writes the
                    // reply itself, naming the wine's place and the place of the reviews, so Gemma cannot drop either.
                    if (askedPlace.isNotBlank()) WineFactsNote.otherPlaceReply(styles, askedPlace)?.let { rendered[block] = it }
                }
            }
        }

        // 3b. "How is Merlot made in Bordeaux?": the French production notes for that grape and place.
        productionBlock(query, countriesNamed)?.let { blocks += it }

        // Wines of a winery, asked for without naming one when none is in mind: Gemma asks which winery.
        if (WineryWinesIntent.asksForUnnamedWinery(query) && resolveWinery(query, countriesNamed.firstOrNull()) == null) {
            blocks += "WINERY\nThe user asks about the wines of a winery but no winery is in mind. Ask which winery they mean before naming any wines."
        }
        var grapeWineriesAdded = false
        // 4a. "Wineries for Merlot": wineries that have reviews of the grape named in the question.
        // A grape and a place together: a region the reviews know (Burgundy, Oregon) gets the reviews' wineries for that grape
        // there; a sub-region, or a region with no reviews of it, falls back to the directory below, which says it does not
        // know the grapes. (The reviews only narrow a grape's wineries to a country or a region, never a sub-region.)
        subRegionNote = null
        val directoryEarly = loadWineries?.let { runCatching { it() }.getOrNull() }
        val regionNamedEarly = directoryEarly?.regionMentioned(query, countriesNamed.firstOrNull() ?: ownCountry.takeIf { it.isNotBlank() })
        if (WineryIntent.asksAboutWineries(query)) {
            // "5 wineries" with no grape named means the open wine's grape.
            val focus = mentioned.firstOrNull()?.let { it.name to it.databaseNames }
                ?: ownVariety.firstOrNull()?.let { it to ownVariety }
            if (focus != null) {
                val wineryCountry = countriesNamed.firstOrNull() ?: ownCountry.takeIf { it.isNotBlank() }
                val count = WineryIntent.requestedCount(query)
                if (regionNamedEarly == null) {
                    // Sent every time the user asks (the same unranked sample), so a repeated or reworded ask still has the list.
                    val topic = WineryTopic(focus, wineryCountry, null)
                    val sample = runCatching { loadGrapeWineries(focus.second, wineryCountry, count, skipFor(topic, false)) }.getOrNull()?.onlyIn(wineryCountry)
                    if (sample != null && sample.wineries.isNotEmpty()) {
                        remember(topic, sample.wineries.map { it.winery })
                        val block = WineFactsNote.grapeWineriesBlock(focus.first, wineryCountry, sample)
                        blocks += block
                        rendered[block] = WineFactsNote.grapeWineriesList(focus.first, wineryCountry, sample)
                        grapeWineriesAdded = true
                    }
                } else if (directoryEarly != null) {
                    val (placeCountry, placeName) = regionNamedEarly
                    if (directoryEarly.isRegion(placeCountry, placeName)) {
                        val topic = WineryTopic(focus, placeCountry, regionNamedEarly)
                        val sample = runCatching { loadGrapeWineriesIn(focus.second, placeCountry, placeName, count, skipFor(topic, false)) }.getOrNull()?.onlyIn(placeCountry)
                        if (sample != null && sample.wineries.isNotEmpty()) {
                            remember(topic, sample.wineries.map { it.winery })
                            val block = WineFactsNote.grapeWineriesBlock(focus.first, placeCountry, sample)
                            blocks += block
                            rendered[block] = WineFactsNote.grapeWineriesList(focus.first, placeCountry, sample, place = directoryEarly.placeLabel(placeCountry, placeName))
                            grapeWineriesAdded = true
                        }
                    } else {
                        subRegionNote = "I do not have grape-specific winery data for $placeName."
                    }
                }
            }
        }

        // 4. Wineries: a named winery's location, or a small sample of the wineries in a place the user names.
        val wineryLoader = loadWineries
        // A winery named in full is looked up even without a word like "winery" ("Tell me about Château Ausone"); a short
        // name ("Ausone") and a sample of the wineries in a place need the question to use a winery word.
        if (wineryLoader != null) {
            val asksWineries = WineryIntent.asksAboutWineries(query)
            val directory = runCatching { wineryLoader() }.getOrNull()
            if (directory != null) {
                // A country the user names is strict. The open wine's country is only a preference: a winery in
                // another country is still found if it is not listed in this one.
                val own = ownCountry.takeIf { it.isNotBlank() }
                // A winery's short name ("Ausone", "Kerner") counts only when the question uses a winery word.
                val shortNames = asksWineries
                val mentioned = countryNamed?.let { directory.findMentioned(query, it, allowShortNames = shortNames) }
                    ?: directory.findMentioned(query, own, allowShortNames = shortNames)
                        .ifEmpty { directory.findMentioned(query, null, allowShortNames = shortNames) }
                val named = mentioned.filter { "${it.winery}|${it.country}|${it.region}".lowercase() !in sentWineries }
                // A winery already sent is not re-sent, and must not turn into a sample of the open wine's country.
                if (mentioned.isNotEmpty() && named.isEmpty()) alreadySentHit = true
                if (mentioned.isNotEmpty() && named.isEmpty()) return blocks.takeIf { it.isNotEmpty() }?.joinToString("\n\n")
                if (named.isNotEmpty()) {
                    sentWineries += named.map { "${it.winery}|${it.country}|${it.region}".lowercase() }
                    val wineryBlock = WineFactsNote.wineriesBlock(named, "entries for wineries named in the question")
                    blocks += wineryBlock
                    rendered[wineryBlock] = named.joinToString(" ") { "${it.winery} is in ${it.place}, ${it.country}." }
                    // The user placed the winery somewhere the directory does not: the app corrects the premise.
                    correctionFor(directory, named, query, countryNamed ?: own)?.let { sentence ->
                        val correction = "Correction: $sentence"
                        blocks += correction
                        rendered[wineryBlock] = ""
                        rendered[correction] = sentence + reviewsOffer(query)
                    }
                } else if (asksWineries && WineryIntent.asksForSeveral(query)) {
                    val region = directory.regionMentioned(query, countryNamed ?: ownCountry.takeIf { it.isNotBlank() })
                    val place = region ?: (countryNamed ?: countriesNamed.firstOrNull() ?: lastCountry ?: own)?.let { it to "" }
                    // A list of wineries needs a country, region or sub-region: with none, Gemma asks for one.
                    // "Where is X located?" about a winery that is not listed is answered as not listed, not by asking for a place.
                    if (place == null && !grapeWineriesAdded && !WineryIntent.WHERE_ONE.containsMatchIn(query)) {
                        blocks += "WHERE\nThe user asks about wineries but has not said where. Before naming any winery, ask which country, region or sub-region they mean."
                    }
                    // Sent every time the user asks, so a repeated or reworded ask still has the list.
                    if (place != null && !grapeWineriesAdded) {
                        val topic = WineryTopic(null, null, place)
                        val sample = directory.sampleIn(place.first, place.second.takeIf { it.isNotBlank() }, WineryIntent.requestedCount(query), skipFor(topic, false))
                            .filter { directory.belongsTo(it, place.first, place.second.takeIf { p -> p.isNotBlank() }) }
                        if (sample.isEmpty()) blocks += WineFactsNote.noNotes("wineries in ${directory.placeLabel(place.first, place.second.takeIf { it.isNotBlank() })}")
                        if (sample.isNotEmpty()) {
                            remember(topic, sample.map { it.winery })
                            val where = directory.placeLabel(place.first, place.second.takeIf { it.isNotBlank() })
                            // A broad place ("Sonoma") covers several listed regions: say so, so each can be offered as an option.
                            val variants = directory.regionVariants(place.first, place.second)
                            val covers = if (variants.size > 1) " (covering the listed regions ${variants.joinToString(", ")}; offer them as options)" else ""
                            val total = directory.countOf(place.first, place.second.takeIf { it.isNotBlank() })
                            val sampleBlock = WineFactsNote.wineriesBlock(
                                sample,
                                "a small, unranked sample of the $total wineries listed in $where$covers; not a complete list and not the best wineries",
                            )
                            blocks += sampleBlock
                            rendered[sampleBlock] = (subRegionNote?.takeIf { grapeNamedInQuestion }?.let { "$it\n\n" }.orEmpty()) +
                                WineFactsNote.directoryWineriesList(sample, where, total, grapeAsked = grapeNamedInQuestion, covering = variants)
                        }
                    }
                }
            }
        }
        return blocks.takeIf { it.isNotEmpty() }?.joinToString("\n\n")
    }

    private fun productionAsk(missing: String) =
        "WINE PRODUCTION\nThe user asks how a wine is made, but I do not know $missing. Ask for it before explaining."

    /**
     * The app's own reply for a production question outside the notes (another grape, or a place the grape has no notes for):
     * "I'm sorry, I do not have production information for Pinot Noir. My knowledge is restricted to Merlot in Bordeaux and Chardonnay in Burgundy."
     */
    private fun noProductionNotes(grape: String?, scope: String) =
        "I'm sorry, I do not have production information${grape?.let { " for $it" }.orEmpty()}. My knowledge is restricted to $scope."

    /** The grapes and places the production notes cover, written for the reply above ("Merlot in Bordeaux and Chardonnay in Burgundy"). */
    private fun productionScope(production: WineProduction?): String =
        production?.grapes?.filter { it.hasFacts }
            ?.map { pg -> "${pg.name} in ${pg.records.map { it.place }.filter { it != production.country }.distinct().joinToString(" and ")}" }
            ?.takeIf { it.isNotEmpty() }?.joinToString(" and ")
            ?: "Merlot in Bordeaux and Chardonnay in Burgundy"

    /** The production steps a question names ("lees stirring", "oak"), as the keys the production notes use. */
    private fun stepsNamed(query: String): Set<String> =
        GrapeProfileInternal.normalize(query).split(' ').mapNotNull { STEP_WORDS[it] }.toSet()

    /**
     * Production questions. Returns a note for Gemma only when the production notes hold what was asked. When they do
     * not, the app writes the reply itself ([kotlinReply]) and Gemma is not called: no notes for the grape, notes only for
     * another place, or a step the notes never mention. Missing a grape or a place, Gemma is told to ask for it.
     */
    private suspend fun productionBlock(query: String, countriesNamed: List<String>): String? {
        val namesWinery = loadReviewWineries?.let { runCatching { it() }.getOrNull() }?.findMentioned(query, null, limit = 1)?.isNotEmpty() == true
        val howMade = ProductionIntent.asksHowMade(query, namesWinery)
        if (!howMade && !ProductionIntent.asksRoleOrStyle(query)) return null
        val production = loadProduction?.let { runCatching { it() }.getOrNull() }
        val directory = loadWineries?.let { runCatching { it() }.getOrNull() }
        val padded = " ${GrapeProfileInternal.normalize(query)} "

        // The grape: named in the question, else the open wine's, else the last one discussed.
        val named = knowledge.findMentioned(query).map { it.grape }
        // "Syrah / Shiraz" is written the way the user said it.
        val grapeLabel = (GrapeVarietyLookup.findMentioned(query).firstOrNull()?.name ?: named.firstOrNull() ?: ownVariety.firstOrNull() ?: lastGrape)
            ?.let { label -> label.split(" / ").let { parts -> parts.firstOrNull { " ${GrapeProfileInternal.normalize(it)} " in padded } ?: parts.first() } }
        val candidates = when {
            named.isNotEmpty() -> named
            ownVariety.isNotEmpty() -> ownVariety.take(1).flatMap { knowledge.find(it).grapes.map { g -> g.grape } }
            else -> listOfNotNull(lastGrape)
        }
        val grape = production?.grapes?.firstOrNull { pg ->
            " ${GrapeProfileInternal.normalize(pg.name)} " in padded ||
                knowledge.find(pg.name).grapes.firstOrNull()?.grape?.let { it in candidates } == true
        }?.takeIf { it.hasFacts }

        // The place: named in the question (a place in any grape's notes, a directory region or a country), else the open wine's.
        val namedPlace = production?.grapes?.firstNotNullOfOrNull { production.placeMentioned(it, query) }
            ?: directory?.regionMentioned(query, null)?.second?.takeIf { it.isNotBlank() }
            ?: countriesNamed.firstOrNull() ?: lastCountry
        val place = namedPlace ?: ownRegion.takeIf { it.isNotBlank() } ?: ownCountry.takeIf { it.isNotBlank() }
        // A step word after "before" or "after" only places the step in time ("sorted before fermentation" asks about sorting).
        // "Malolactic fermentation" is one step, not malolactic plus fermentation.
        val steps = stepsNamed(query.replace(Regex("\\b(before|after|prior to)\\s+\\w+|(?<=malolactic)\\s+fermentation", RegexOption.IGNORE_CASE), " "))
            .let { named ->
                // "Role" and "style" name a step in "What styles of Merlot are made in Bordeaux?", not in "How is it made in a modern style?"
                // or beside another step.
                val others = named - setOf("grape_role", "style")
                if (others.isNotEmpty() || Regex("\\bhow\\b", RegexOption.IGNORE_CASE).containsMatchIn(query)) others else named
            }

        fun reply(text: String): String? { kotlinReply = text; return null }
        val scope = productionScope(production)
        // The places a grape has its own notes for, beneath the country (Bordeaux for Merlot).
        fun regionsOf(pg: ProductionGrape) = pg.records.map { it.place }.filter { it != production?.country }.distinct()
        // A place the notes speak for: in the grape's tree and under one of the regions that have their own notes.
        fun covered(pg: ProductionGrape, at: String): Boolean {
            val path = production?.pathTo(pg, at) ?: return false
            val regions = regionsOf(pg)
            return regions.isEmpty() || path.any { it in regions }
        }
        fun otherPlaceReply(pg: ProductionGrape, said: String): String? {
            val regions = regionsOf(pg)
            return reply(noProductionNotes(pg.name, scope))
        }

        // Role or style is a production question only for a grape and place the notes cover ("What role does Merlot play in Bordeaux?").
        if (!howMade && (grape == null || place == null || !covered(grape, place))) return null

        // A step named in the question (lees stirring, malolactic, oak): only the notes for the named step(s) are sent, and the
        // app writes the "no information" reply when the notes never mention the step.
        if (steps.isNotEmpty()) {
            if (production == null) return null
            if (grapeLabel != null && grape == null) return reply(noProductionNotes(grapeLabel, scope))
            val pg = grape ?: production.grapes.firstOrNull { g ->
                g.hasFacts && production.resolve(g, production.country).facts.any { it.key in steps }
            } ?: return reply(ChatFlowText.NO_INFORMATION)
            val at = when {
                place == null || place == production.country -> production.country
                covered(pg, place) -> place
                else -> return otherPlaceReply(pg, place)
            }
            val resolved = production.resolve(pg, at)
            val matching = resolved.facts.filter { it.key in steps }
            if (matching.isEmpty()) return reply(ChatFlowText.NO_INFORMATION)
            if (!sentProduction.add("${pg.name}|$at|${steps.sorted()}".lowercase())) { alreadySentHit = true; return null }
            return WineFactsNote.productionBlock(pg.name, at, production.country, ResolvedProduction(matching, resolved.sources, resolved.confidence))
        }

        // How something is made needs a grape and a place. Whichever is missing, Gemma asks for.
        if (grapeLabel != null && grape == null) return reply(noProductionNotes(grapeLabel, scope))
        if (production == null) return if (grapeLabel == null && place == null) productionAsk("which grape, or which country, region or sub-region") else null
        if (grapeLabel == null) {
            val frenchPlace = place != null && production.grapes.any { it.hasFacts && production.pathTo(it, place) != null }
            return when {
                place == null -> productionAsk("which grape, or which country, region or sub-region")
                frenchPlace -> productionAsk("which grape")
                else -> reply(noProductionNotes(null, scope))
            }
        }
        val pg = grape ?: return null
        if (place == null) return productionAsk("which region or sub-region (the notes are for ${regionsOf(pg).joinToString(" and ").ifBlank { production.country }})")
        if (place == production.country) {
            return "WINE PRODUCTION\nThe user asks how ${pg.name} is made, but only the country is known. Ask which region or sub-region of ${regionsOf(pg).joinToString(" or ")} they mean before explaining."
        }
        if (!covered(pg, place)) return otherPlaceReply(pg, place)
        val resolved = production.resolve(pg, place)
        if (resolved.facts.isEmpty()) return reply(noProductionNotes(pg.name, scope))
        if (!sentProduction.add("${pg.name}|$place".lowercase())) { alreadySentHit = true; return null }
        return WineFactsNote.productionBlock(pg.name, place, production.country, resolved)
    }

    /**
     * The winery a question is about: one it names (matched to the reviews' own spelling), else, when it points back
     * ("their other wines", "this winery's bottles"), the winery in the conversation or the open wine's.
     */
    private suspend fun resolveWinery(query: String, country: String?): String? {
        val index = loadReviewWineries?.let { runCatching { it() }.getOrNull() }
        val named = index?.findMentioned(query, country, limit = 1)?.firstOrNull()
            ?: index?.findMentioned(query, null, limit = 1)?.firstOrNull()
        if (named != null) return named.winery
        if (!WineryWinesIntent.refersBack(query) && !WineryWinesIntent.asksForUnnamedWinery(query)) return null
        return lastWinery ?: ownWinery.takeIf { it.isNotBlank() }
    }

    /** "Wines from this winery": up to five of the wines the reviews hold for it, with their details. */
    private suspend fun wineryWinesAnswer(query: String): String? {
        val asks = WineryWinesIntent.asksAboutWines(query)
        val more = lastWinery != null && WineryWinesIntent.asksForMore(query) && asks
        if (!asks && !more) return null
        val winery = resolveWinery(query, CountryMentions.find(query).firstOrNull()) ?: return null
        // A wine or winery put in the wrong place is corrected first, and its reviews are only offered, not listed.
        loadWineries?.let { runCatching { it() }.getOrNull() }?.let { directory ->
            correctionFor(directory, directory.findMentioned(query, null), query, null)?.let { return it + reviewsOffer(query) }
        }
        val key = winery.lowercase()
        val sameAsLast = lastWinery?.equals(winery, ignoreCase = true) == true
        val skip = if (more && sameAsLast) sentWines[key].orEmpty().toSet() else emptySet<String>().also { sentWines.remove(key) }
        val sample = runCatching {
            loadWineryWines(winery, null, WineryIntent.requestedCount(query, WineryWinesIntent.DEFAULT_WINES), skip)
        }.getOrNull()
        lastWinery = winery
        if (sample == null || sample.wines.isEmpty()) {
            return if (skip.isNotEmpty()) "That is every wine I have listed for $winery. Ask about another winery and I can list its wines."
            else ChatFlowText.NO_INFORMATION
        }
        sentWines.getOrPut(key) { mutableSetOf() } += sample.wines.map { it.name.lowercase() }
        return WineFactsNote.wineryWinesList(sample, more && sameAsLast)
    }

    override suspend fun wineryList(query: String): String? {
        clarificationFor(query)?.let { return it }
        unanswerableReply(query)?.let { return it }
        val question = standalone(query)
        return wineryListFor(question)?.also { noteTurn(question) }
    }

    private suspend fun wineryListFor(query: String): String? {
        wineryWinesAnswer(query)?.let { return it }
        val more = lastWineryTopic != null && WineryIntent.asksForMore(query)
        if (!more && !WineryIntent.asksForList(query) && !(chatFollowUps && WineryIntent.asksAboutWineries(query) && Regex("(?i)\\b(?:know|have)\\s+(?:any|some)\\b").containsMatchIn(query))) return null
        val count = WineryIntent.requestedCount(query)
        val countriesNamed = CountryMentions.find(query)
        val grapeNamed = GrapeVarietyLookup.findMentioned(query).firstOrNull()
        val directory = loadWineries?.let { runCatching { it() }.getOrNull() }
        countriesNamed.firstOrNull()?.let { lastCountry = it }
        val wineryCountry = countriesNamed.firstOrNull() ?: lastCountry ?: ownCountry.takeIf { it.isNotBlank() }
        val region = directory?.regionMentioned(query, wineryCountry)
        if (chatFollowUps && region != null) lastCountry = region.first
        // "10 more" names nothing new, so it continues the last list. Anything named starts (or continues) that topic.
        val topic = if (more && grapeNamed == null && countriesNamed.isEmpty() && region == null) lastWineryTopic!! else {
            // A grape (named, or the open wine's) gives wineries with reviews of it, otherwise the place named.
            val focus = grapeNamed?.let { it.name to it.databaseNames } ?: ownVariety.firstOrNull()?.let { it to ownVariety }
            when {
                focus != null -> WineryTopic(focus, if (chatFollowUps) region?.first ?: wineryCountry else wineryCountry, null)
                else -> WineryTopic(null, null, region ?: wineryCountry?.let { it to "" } ?: return null)
            }
        }
        val skip = skipFor(topic, more)
        // A grape with a region or sub-region named: the reviews' wineries for a region they know, otherwise the directory.
        if (topic.grape != null && region != null && directory != null && grapeNamed != null && !more) {
            val (placeCountry, placeName) = region
            val placeTopic = WineryTopic(topic.grape, placeCountry, region)
            if (directory.isRegion(placeCountry, placeName)) {
                val sample = runCatching { loadGrapeWineriesIn(topic.grape.second, placeCountry, placeName, count, skipFor(placeTopic, false)) }.getOrNull()?.onlyIn(placeCountry)
                if (sample != null && sample.wineries.isNotEmpty()) {
                    remember(placeTopic, sample.wineries.map { it.winery })
                    return WineFactsNote.grapeWineriesList(topic.grape.first, placeCountry, sample, place = directory.placeLabel(placeCountry, placeName))
                }
            }
            val directoryTopic = WineryTopic(null, null, region)
            val list = directoryList(directory, directoryTopic, count, false, grapeAsked = true) ?: return null
            return if (directory.isRegion(placeCountry, placeName)) list else "I do not have grape-specific winery data for $placeName.\n\n$list"
        }
        if (topic.grape != null) {
            val sample = runCatching { loadGrapeWineries(topic.grape.second, topic.country, count, skip) }.getOrNull()?.onlyIn(topic.country)
            if (sample != null && sample.wineries.isNotEmpty()) {
                remember(topic, sample.wineries.map { it.winery })
                return WineFactsNote.grapeWineriesList(topic.grape.first, topic.country, sample, more)
            }
            if (more) return noMoreWineries(topic)
            // No reviews for that grape: fall back to the open wine's country in the directory.
            val fallback = wineryCountry?.let { it to "" } ?: return null
            return directoryList(directory ?: return null, WineryTopic(null, null, fallback), count, false)
        }
        return directoryList(directory ?: return null, topic, count, more)
    }

    private fun directoryList(directory: WineriesDirectory, topic: WineryTopic, count: Int, more: Boolean, grapeAsked: Boolean = false): String? {
        val place = topic.place ?: return null
        val sample = directory.sampleIn(place.first, place.second.takeIf { it.isNotBlank() }, count, skipFor(topic, more))
            .filter { directory.belongsTo(it, place.first, place.second.takeIf { p -> p.isNotBlank() }) }
        if (sample.isEmpty()) return if (more) noMoreWineries(topic) else null
        remember(topic, sample.map { it.winery })
        return WineFactsNote.directoryWineriesList(
            sample, directory.placeLabel(place.first, place.second.takeIf { it.isNotBlank() }),
            directory.countOf(place.first, place.second.takeIf { it.isNotBlank() }), more, grapeAsked = grapeAsked,
        )
    }

    private fun noMoreWineries(topic: WineryTopic): String {
        val what = topic.grape?.let { "with reviews of ${it.first}${topic.country?.let { c -> " in $c" }.orEmpty()}" }
            ?: "in ${listOfNotNull(topic.place?.second?.takeIf { it.isNotBlank() }, topic.place?.first).joinToString(", ")}"
        return "That is every winery I have listed $what. Ask about another grape, region or country and I can list wineries there."
    }

    override fun refreshFacts() {
        sentGrapes.clear(); sentKaggleExtracted.clear(); sentWineries.clear()
        sentReviews.clear(); sentProduction.clear(); sentAskPlace.clear()
    }

    override fun reset() {
        sentGrapes.clear()
        sentGrapes.keep(ownGrapes)
        sentKaggleExtracted.clear()
        sentWineries.clear()
        sentReviews.clear()
        sentProduction.clear()
        lastGrape = null
        sentWineryNames.clear()
        lastWineryTopic = null
        offeredCountries.clear()
        offeredCountries += ownGroupNames
    }

    internal companion object {
        const val MAX_GRAPES = 2

        /** Wording that asks for a grape to be explained, so a winery answer cannot be templated alone. */
        val EXPLAINS = Regex(
            "\\b(describe|explain|tell\\s+me\\s+(more\\s+)?about|what\\s+(is|are|does|do)|what's|tastes?|flavou?rs?|difference|different|compare|why|how|body|tannins?|acidity|sweet\\w*)\\b",
            RegexOption.IGNORE_CASE,
        )

        /** Everyday question and review wording, never part of a wine's name. */
        val REVIEW_WORDS = setOf(
            "what", "whats", "how", "who", "which", "does", "did", "have", "has", "are", "was", "were", "the", "and", "for", "from", "about",
            "with", "that", "this", "tell", "say", "says", "said", "saying", "think", "thinks", "thought", "feel", "people", "folks", "others",
            "everyone", "everybody", "they", "their", "them", "you", "your", "can", "could", "would", "should", "please", "wine", "wines",
            "review", "reviews", "reviewed", "reviewer", "reviewers", "critic", "critics", "opinion", "opinions", "feedback", "enthusiast",
            "enthusiasts", "expert", "experts", "consensus", "like", "good", "any", "some", "more", "much", "very", "its", "give", "show",
            "other", "another", "others", "ones", "most", "many", "all", "every", "anyone", "anybody", "else", "been", "being", "ever", "into", "each", "when", "where", "why", "lovers", "drinkers", "also", "there", "than", "then", "yes", "not", "but", "just", "bottle", "winery", "taste", "tastes",
        )

        /** Words for a production step, mapped to the key the production notes use for it. None may be a word another intent owns (see [ProductionIntent]). */
        val STEP_WORDS = mapOf(
            "lees" to "lees", "stirring" to "lees", "malolactic" to "malolactic", "mlf" to "malolactic",
            "oak" to "maturation", "barrel" to "maturation", "barrels" to "maturation", "barrique" to "maturation", "barriques" to "maturation",
            "maturation" to "maturation", "matured" to "maturation",
            "fermentation" to "fermentation", "fermented" to "fermentation", "ferment" to "fermentation", "yeast" to "fermentation", "yeasts" to "fermentation",
            "pressing" to "pressing", "pressed" to "pressing", "harvest" to "harvest", "harvested" to "harvest",
            "clarification" to "clarification", "settling" to "clarification", "maceration" to "maceration", "skin" to "maceration", "skins" to "maceration",
            "destemming" to "destemming_crushing", "crushing" to "destemming_crushing", "blending" to "blending", "blended" to "blending",
            "filtration" to "filtration", "bottling" to "bottling", "sorting" to "sorting", "sorted" to "sorting",
            "destemmed" to "destemming_crushing", "settled" to "clarification", "juice" to "clarification", "role" to "grape_role", "style" to "style", "styles" to "style",
        )
    }
}
