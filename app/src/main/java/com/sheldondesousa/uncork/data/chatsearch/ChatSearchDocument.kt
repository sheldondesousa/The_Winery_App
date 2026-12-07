package com.sheldondesousa.uncork.data.chatsearch

import java.nio.ByteBuffer
import java.nio.ByteOrder

internal data class ChatSearchDocument(
    val id: String,
    val sourceType: String,
    val sourceRecordId: String,
    val wineName: String? = null,
    val winery: String? = null,
    val grape: String? = null,
    val country: String? = null,
    val province: String? = null,
    val subRegion: String? = null,
    val rating: Int? = null,
    val searchText: String,
)

internal object ChatVectorCodec {
    const val DIMENSIONS = 768
    fun encode(vector: FloatArray): ByteArray {
        require(valid(vector)) { "Invalid Chat embedding" }
        return ByteBuffer.allocate(DIMENSIONS * 4).order(ByteOrder.LITTLE_ENDIAN).apply {
            vector.forEach { putFloat(it) }
        }.array()
    }
    fun decode(blob: ByteArray): FloatArray? {
        if (blob.size != DIMENSIONS * 4) return null
        val buffer = ByteBuffer.wrap(blob).order(ByteOrder.LITTLE_ENDIAN)
        return FloatArray(DIMENSIONS) { buffer.float }.takeIf(::valid)
    }
    private fun valid(vector: FloatArray) = vector.size == DIMENSIONS && vector.all { it.isFinite() } && vector.any { it != 0f }
}

internal data class ChatSearchFilters(
    val countries: List<String> = emptyList(),
    val provinces: List<String> = emptyList(),
    val subRegions: List<String> = emptyList(),
    val grapes: List<String> = emptyList(),
    val minRating: Int? = null,
    val maxRating: Int? = null,
    val sourceType: String? = null,
    val wineries: List<String> = emptyList(),
) {
    fun sql(): Pair<String, Array<String>> {
        val clauses = mutableListOf<String>()
        val args = mutableListOf<String>()
        fun values(column: String, values: List<String>) {
            if (values.isNotEmpty()) {
                clauses += "$column IN (${values.joinToString { "?" }})"
                args += values
            }
        }
        values("country_key", countries)
        values("province_key", provinces)
        values("sub_region_key", subRegions)
        values("grape_key", grapes)
        values("winery", wineries)
        minRating?.let { clauses += "rating >= ?"; args += it.toString() }
        maxRating?.let { clauses += "rating <= ?"; args += it.toString() }
        sourceType?.let { clauses += "source_type = ?"; args += it }
        return clauses.joinToString(" AND ").ifEmpty { "1=1" } to args.toTypedArray()
    }
}
