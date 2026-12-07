package com.sheldondesousa.uncork.model

/** Suggestions use known grape/place names only. A near match never becomes a search without confirmation. */
data class ChatSpellingSuggestion(val original: String, val replacement: String, val question: String)

internal class ChatSpellingMatcher(names: Map<String, List<String>>) {
    private data class Name(val text: String, val key: String, val kind: String)
    private val names = names.flatMap { (kind, values) -> values.map { Name(it, it.chatNormalized(), kind) } }
        .filter { it.key.length >= 4 && it.key !in STOP }.distinctBy { it.key to it.kind }
    private val byLength = this.names.groupBy { it.key.length }
    private val exact = this.names.map { it.key }.toSet()
    private val words = Regex("""[\p{L}\p{N}]+(?:[-'’][\p{L}\p{N}]+)*""")

    fun suggest(question: String): ChatSpellingSuggestion? {
        val tokens = words.findAll(question).toList()
        for (size in minOf(4, tokens.size) downTo 1) for (start in 0..tokens.size-size) {
            val range = tokens[start].range.first..tokens[start+size-1].range.last
            val original = question.substring(range); val key = original.chatNormalized()
            if (key.length < 4 || key in exact || key.split(' ').any { it in STOP }) continue
            val matches = (key.length-1..key.length+1).flatMap { byLength[it].orEmpty() }
                .filter { oneEdit(key, it.key) }.distinctBy { it.key }
            if (matches.size == 1) {
                val name = matches.single().text
                return ChatSpellingSuggestion(original, name, question.replaceRange(range, name))
            }
        }
        return null
    }

    fun entities(question: String): Map<String, Set<String>> {
        val key = " ${question.chatNormalized()} "
        return names.filter { key.contains(" ${it.key} ") }.groupBy { it.kind }.mapValues { it.value.map { n -> n.key }.toSet() }
    }

    fun replaceSubject(question: String, correction: String): String {
        if (Regex("^(tell|how|what|where|which|name|list|can|do|is|are)\\b", RegexOption.IGNORE_CASE).containsMatchIn(correction)) return correction
        val value = correction.trim().trimEnd('.', '?', '!')
        val originalWords = words.findAll(question).toList()
        // Transposition/missing-letter corrections preserve the entire original question.
        for (size in minOf(4, originalWords.size) downTo 1) for (start in 0..originalWords.size-size) {
            val range = originalWords[start].range.first..originalWords[start+size-1].range.last
            if (oneEdit(question.substring(range).chatNormalized(), value.chatNormalized())) return question.replaceRange(range, value)
        }
        val kinds = names.filter { it.key == value.chatNormalized() }.map { it.kind }.toSet()
        val old = names.filter { it.kind in kinds && " ${question.chatNormalized()} ".contains(" ${it.key} ") }.maxByOrNull { it.key.length }
        if (old != null) return Regex(Regex.escape(old.text), RegexOption.IGNORE_CASE).replaceFirst(question, value)
        val tail = Regex("(?i)\\b(?:about|in|from)\\s+([^?!.]+)[?!.]*$").find(question)
        return if (tail != null) question.replaceRange(tail.groups[1]!!.range, value)
            else if (names.any { it.key == question.chatNormalized() }) "Tell me about $value"
            else question.trimEnd('?', '.', '!') + " in $value?"
    }

    fun safeRewrite(original: String, rewritten: String): Boolean {
        val current = entities(original); val proposed = entities(rewritten)
        if (current.any { (kind, values) -> !proposed[kind].orEmpty().containsAll(values) }) return false
        val currentPlaces = current.filterKeys { it != "grape" }.values.flatten().toSet()
        val proposedPlaces = proposed.filterKeys { it != "grape" }.values.flatten().toSet()
        if (currentPlaces.isNotEmpty() && !currentPlaces.containsAll(proposedPlaces)) return false
        if (Regex("^(tell me about|what is|what are)\\b", RegexOption.IGNORE_CASE).containsMatchIn(original)) {
            if (current.isNotEmpty() && proposed.any { (kind, values) -> !current[kind].orEmpty().containsAll(values) }) return false
            val topics = listOf("history", "production", "fermentation", "reviews", "wineries", "ratings")
            if (topics.any { Regex("\\b$it\\b", RegexOption.IGNORE_CASE).containsMatchIn(rewritten) &&
                    !Regex("\\b$it\\b", RegexOption.IGNORE_CASE).containsMatchIn(original) }) return false
        }
        return true
    }

    companion object {
        private val STOP = setOf("tell","about","please","wine","wines","grape","grapes","where","which","what","does","made","make","there","their","these","those","other","some","from","with","region","regions","history","origin","production","produced","review","reviews","rating","ratings","country","countries","winery","wineries","something","information","interested","mean","meant","correct","correction","would","like","know","have","that","this","show","more","give","list","fact","facts","taste","tasting","notes","body","acidity","tannin","fermentation","fermented")
        fun oneEdit(a: String, b: String): Boolean {
            if (a == b || kotlin.math.abs(a.length-b.length) > 1) return false
            if (a.length == b.length) {
                val diff = a.indices.filter { a[it] != b[it] }
                return diff.size == 1 || diff.size == 2 && diff[1] == diff[0]+1 && a[diff[0]] == b[diff[1]] && a[diff[1]] == b[diff[0]]
            }
            val short = if (a.length < b.length) a else b; val long = if (a.length < b.length) b else a
            var i=0; var j=0; var skipped=false
            while (i < short.length && j < long.length) {
                if (short[i] == long[j]) { i++; j++ } else { if (skipped) return false; skipped=true; j++ }
            }
            return true
        }
    }
}

/** Corrections replace an active question, not append another conflicting subject to memory. */
internal class ChatCorrectionState {
    data class Decision(val question: String, val prompt: String? = null, val replaceOriginal: String? = null,
                        val discardSummary: String? = null, val resetContext: Boolean = false)
    private data class Pending(val target: String, val spelling: ChatSpellingSuggestion, val waitingForSpelling: Boolean = false)
    private var pending: Pending? = null
    private var lastCompleted: String? = null
    fun clear() { pending=null; lastCompleted=null }
    fun completed(question: String) { lastCompleted=question }

    fun prepare(query: String, suggest: (String) -> ChatSpellingSuggestion?, replace: (String, String) -> String): Decision {
        val normalized=query.chatNormalized()
        val correction = Regex("(?i)^\\s*(?:i meant|i mean|correction|correct that to|change that to)[: ,]*\\s+(.+)$").find(query)?.groupValues?.get(1)
        val waiting=pending
        if (waiting != null) {
            if (normalized in setOf("yes","yes please","yep","yeah","correct","thats right","that is right")) {
                if (waiting.waitingForSpelling) return Decision(query, "Please enter the correct spelling.")
                pending=null
                return Decision(waiting.spelling.question, replaceOriginal=waiting.target, resetContext=true)
            }
            if (normalized in setOf("no","nope","no thanks","not that")) {
                pending=waiting.copy(waitingForSpelling=true)
                return Decision(query, "Please enter the correct spelling.")
            }
            if (correction != null || waiting.waitingForSpelling && query.trim().split(' ').size <= 4) {
                pending=null
                val corrected=replace(waiting.target, correction ?: query)
                return check(corrected, suggest, waiting.target, null)
            }
            pending=null // A new complete question cancels the suggestion.
        }
        if (correction != null && lastCompleted != null) {
            val old=lastCompleted!!; lastCompleted=null
            return check(replace(old, correction), suggest, old, old)
        }
        return check(query, suggest, null, null)
    }
    private fun check(question: String, suggest: (String) -> ChatSpellingSuggestion?, old: String?, discard: String?): Decision {
        val match=suggest(question)
        if (match != null) {
            pending=Pending(question,match)
            return Decision(question,"Did you mean ${match.replacement}?",old,discard,old != null)
        }
        return Decision(question, replaceOriginal=old,discardSummary=discard,resetContext=old != null)
    }
}
