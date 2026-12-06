package com.sheldondesousa.uncork.data.knowledge

/** One representation for unavailable factual values. None and Not applicable retain their meaning. */
object MissingData {
    const val UNKNOWN = "Unknown"
    fun isKnown(value: String?): Boolean = !value.isNullOrBlank() &&
        !value.trim().equals(UNKNOWN, true) && value.trim() != "-" && !value.trim().equals("null", true)
    fun text(value: String?): String = if (isKnown(value)) value!! else UNKNOWN
    fun list(values: List<String>): List<String> = values.filter(::isKnown).ifEmpty { listOf(UNKNOWN) }
}
