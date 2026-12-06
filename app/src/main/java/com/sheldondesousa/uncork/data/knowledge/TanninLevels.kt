package com.sheldondesousa.uncork.data.knowledge

// Generated from assets/knowledge/tannin_aliases.csv. Run scripts/standardize_tannin.py after editing it.
object TanninLevels {
    val levels = listOf("None", "Low", "Medium", "High", "Low to Medium", "Medium to High", "Low to High", "Unknown", "Not applicable")
    private val aliases = linkedMapOf(
        "None" to "None",
        "no tannin" to "None",
        "no tannins" to "None",
        "Low" to "Low",
        "low tannin" to "Low",
        "low tannins" to "Low",
        "Smooth" to "Low",
        "soft tannin" to "Low",
        "mellow tannin" to "Low",
        "Medium" to "Medium",
        "medium tannin" to "Medium",
        "medium tannins" to "Medium",
        "Moderate" to "Medium",
        "moderate tannin" to "Medium",
        "High" to "High",
        "high tannin" to "High",
        "high tannins" to "High",
        "Astringent" to "High",
        "Firm" to "High",
        "Very firm" to "High",
        "firm tannins" to "High",
        "very firm tannins" to "High",
        "Unknown" to "Unknown",
        "null" to "Unknown",
        "" to "Unknown",
        "Not applicable" to "Not applicable",
        "low to medium" to "Low to Medium",
        "low-to-medium" to "Low to Medium",
        "medium to high" to "Medium to High",
        "medium-to-high" to "Medium to High",
        "low to high" to "Low to High",
        "low-to-high" to "Low to High",
        "Moderate (softer than Cabernet Sauvignon)" to "Medium",
        "Firm but velvety (softer than Cabernet Sauvignon)" to "High",
        "Firm but velvety" to "High",
    )
    fun normalize(value: String?): String {
        val text = value.orEmpty().trim().removeSuffix("*").trim()
        return aliases.entries.firstOrNull { it.key.equals(text, ignoreCase = true) }?.value ?: "Unknown"
    }
    fun limitedEvidence(value: String?): Boolean = value.orEmpty().trim().endsWith("*")

    /** Conservative free-text matching: descriptors alone never establish a quantity. */
    fun fromText(value: String): String? {
        val text = value.lowercase().replace('-', ' ')
            .replace(Regex("\\b(low|medium|high)\\s+(body|bodied|acidity|acid)\\b"), " ")
        if (Regex("\\b(not|no|without|less)\\b").containsMatchIn(text)) {
            return if (text.trim() in listOf("no tannin", "no tannins", "none")) "None" else null
        }
        val occupied = BooleanArray(text.length)
        val found = mutableSetOf<String>()
        aliases.filterKeys { it.isNotBlank() }.entries.sortedByDescending { (if (it.value.contains(" to ")) 10000 else 0) + it.key.length }.forEach { entry ->
            val pattern = Regex("(?<![a-z])" + Regex.escape(entry.key.lowercase().replace('-', ' ')) + "(?![a-z])")
            pattern.findAll(text).forEach { match ->
                if (match.range.none { occupied[it] }) {
                    match.range.forEach { occupied[it] = true }
                    found += entry.value
                }
            }
        }
        return found.filter { it != "Unknown" && it != "Not applicable" }.singleOrNull()
    }
}
