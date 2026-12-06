package com.sheldondesousa.uncork.model

import android.util.Log
import kotlinx.coroutines.CancellationException

/** Only attached to Chat. Existing exact lookups and refusals always take precedence. */
internal class ChatSemanticExtras(
    private val exact: AskExtras,
    private val reportFailure: (Exception) -> Unit = { Log.w("ChatEmbeddings", "Meaning matching unavailable; using existing Chat lookup.", it) },
    private val search: suspend (String) -> String?,
) : AskExtras {
    override suspend fun forQuestion(query: String): String? = lookup(query).context
    override suspend fun wineryList(query: String): String? = exact.wineryList(query)
    override fun reset() = exact.reset()

    override suspend fun lookup(query: String): AskLookup {
        val result = exact.lookup(query)
        if (ChatSearchQuery.usesOriginalSearch(query)) return result
        if (result.refusal != null || result.outcome != AskLookupOutcome.NO_EXTRA_NEEDED || !result.context.isNullOrBlank()) return result
        // No indexed source establishes live prices, availability or current ratings.
        if (UnanswerableIntent.missingData(query) != null) return result
        return try {
            val semantic = search(query)
            if (semantic != null) AskLookup(listOfNotNull(result.context, semantic).joinToString("\n\n"), rewritten = result.rewritten)
            else result
        } catch (cancelled: CancellationException) {
            throw cancelled
        } catch (error: Exception) {
            reportFailure(error)
            result
        }
    }
}

internal object ChatSemanticRanking {
    // Provisional experiment setting; calibrate with real paraphrase and unrelated-question evaluations.
    const val MIN_SCORE = 0.65
    const val MAX_RESULTS = 2

    fun cosine(a: FloatArray, b: FloatArray): Double {
        if (a.isEmpty() || a.size != b.size || a.any { !it.isFinite() } || b.any { !it.isFinite() }) return -1.0
        var dot = 0.0
        var aa = 0.0
        var bb = 0.0
        for (i in a.indices) {
            dot += a[i].toDouble() * b[i]
            aa += a[i].toDouble() * a[i]
            bb += b[i].toDouble() * b[i]
        }
        return if (aa == 0.0 || bb == 0.0) -1.0 else (dot / kotlin.math.sqrt(aa * bb)).coerceIn(-1.0, 1.0)
    }

    fun select(query: FloatArray, documents: List<FloatArray>): List<Int> = documents.indices
        .map { it to cosine(query, documents[it]) }
        .filter { it.second >= MIN_SCORE }
        .sortedByDescending { it.second }
        .take(MAX_RESULTS)
        .map { it.first }
}
