package com.sheldondesousa.uncork.model

import com.sheldondesousa.uncork.data.reviews.GrapeVarieties

/** Only Chat normalises plural forms; names and exact filters still come from the grape catalogue. */
internal object ChatGrapeNames {
    private val plurals by lazy {
        GrapeVarieties.all.flatMap { it.databaseNames }.distinct()
            .filterNot { it.endsWith("s", ignoreCase = true) }
            .sortedByDescending { it.length }
            .map { name -> Regex("(?<![\\p{L}\\p{N}])${Regex.escape(name)}s(?![\\p{L}\\p{N}])", RegexOption.IGNORE_CASE) to name }
    }
    fun canonicalQuestion(query: String): String = plurals.fold(query) { text, (pattern, name) -> pattern.replace(text, name) }
}
