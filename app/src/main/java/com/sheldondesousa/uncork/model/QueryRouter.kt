package com.sheldondesousa.uncork.model

/** Initial, uncalibrated settings. No eval tuning has been performed. */
internal object ChatRoutingConfig {
    const val USE_LLM_ROUTING = false
    const val HIGH_CONF = 0.65
    const val LOW_CONF = 0.45
    const val MARGIN = 0.04
    const val MAX_RESULTS = 5
}
internal enum class RouteConfidence { CLEAR, CLOSE, NEEDS_CLARIFICATION }
internal data class RouteResult(val sources: Set<String>, val scores: Map<String, Double>, val confidence: RouteConfidence)

/** Question embeddings classify intent; entities never select a source here. */
internal class QueryRouter(private val examples: Map<String, List<FloatArray>>) {
    init { require(examples.size == 5 && examples.values.all { it.size >= 3 }) }
    fun route(query: FloatArray): RouteResult = decide(examples.mapValues { (_, vectors) ->
        vectors.map { ChatSemanticRanking.cosine(query, it) }.sortedDescending().take(3).average()
    })
    companion object {
        fun decide(scores: Map<String, Double>): RouteResult {
            require(scores.size >= 2 && scores.values.all { it.isFinite() })
            val ranked = scores.entries.sortedWith(compareByDescending<Map.Entry<String, Double>> { it.value }.thenBy { it.key })
            val first = ranked[0]; val second = ranked[1]; val gap = first.value - second.value
            return when {
                first.value < ChatRoutingConfig.LOW_CONF -> RouteResult(emptySet(), scores, RouteConfidence.NEEDS_CLARIFICATION)
                first.value >= ChatRoutingConfig.HIGH_CONF && gap >= ChatRoutingConfig.MARGIN -> RouteResult(setOf(first.key), scores, RouteConfidence.CLEAR)
                gap < ChatRoutingConfig.MARGIN -> RouteResult(linkedSetOf(first.key, second.key), scores, RouteConfidence.CLOSE)
                else -> RouteResult(emptySet(), scores, RouteConfidence.NEEDS_CLARIFICATION)
            }
        }
        fun needsRewrite(query: String): Boolean = query.chatNormalized().split(' ').size <= 4 ||
            Regex("""(?i)\b(it|its|that|this|they|them|there|here|those|these|other|more|same|region|area|place)\b""").containsMatchIn(query)
    }
}
