package com.sheldondesousa.uncork.data.chatsearch

import android.content.Context
import android.database.sqlite.SQLiteDatabase
import com.sheldondesousa.uncork.data.knowledge.WineriesDirectory
import org.json.JSONArray
import org.json.JSONObject
import java.io.File

/** Resolves a search hit against the actual current source, never the index's copied description. */
internal class ChatCurrentSources(
    private val context: Context,
    private val localSourceDirectory: File? = null,
    private val reviewFile: File = File(context.noBackupFilesDir, "wine-reviews/wine_reviews.db"),
) {
    private val cache = mutableMapOf<String, Map<String, JSONObject>>()
    private val production by lazy {
        com.sheldondesousa.uncork.data.knowledge.WineProduction.fromJson(text("knowledge/french_wine_production.json"))
    }
    fun readableProduction(record: JSONObject): JSONObject = ChatProductionContext.enrich(production, record)
    fun productionPath(grape: String, place: String): List<String>? = production.grape(grape)?.let { production.pathTo(it, place) }
    private fun text(asset: String): String = if (localSourceDirectory == null) {
        context.assets.open(asset).bufferedReader().use { it.readText() }
    } else {
        File(localSourceDirectory, asset).bufferedReader().use { it.readText() }
    }
    fun resolve(type: String, id: String): JSONObject? {
        if (type == "wine_review") return review(id)
        val records = cache.getOrPut(type) {
            when (type) {
                "grape_profile" -> text("knowledge/grape_profile_internal.jsonl").lineSequence().filter(String::isNotBlank)
                    .map(::JSONObject).associateBy { it.getString("grape") }
                "regional_profile" -> {
                    val array = JSONArray(text("grape_profile_kaggle_extracted.json"))
                    (0 until array.length()).map { array.getJSONObject(it) }.associateBy { row ->
                        JSONArray(listOf("country", "province", "variety").map { row.opt(it) }).toString()
                    }
                }
                "winery" -> text("knowledge/wineries_directory.csv").lineSequence().filter(String::isNotBlank).drop(1)
                    .map { WineriesDirectory.parseCsvLine(it) }.filter { it.size >= 4 }.associate { fields ->
                        JSONArray(fields.take(4)).toString() to JSONObject().apply {
                            listOf("country", "region", "sub_region", "winery").forEachIndexed { i, key -> put(key, fields[i]) }
                        }
                    }
                "production" -> {
                    val root = JSONObject(text("knowledge/french_wine_production.json"))
                    val grapes = root.getJSONArray("grapes")
                    buildMap {
                        for (g in 0 until grapes.length()) {
                            val grape = grapes.getJSONObject(g); val records = grape.getJSONArray("records")
                            for (r in 0 until records.length()) {
                                val row = records.getJSONObject(r)
                                put(row.getString("id"), JSONObject().put("country", root.getString("country"))
                                    .put("grape", grape.getString("name")).put("record", row))
                            }
                        }
                    }
                }
                else -> emptyMap()
            }
        }
        // JSON key formatting differs between Android and Python for a few escape sequences;
        // parse composite IDs and reserialize before resolving them locally.
        val key = if (type in setOf("regional_profile", "winery")) JSONArray(id).toString() else id
        return records[key]
    }

    private fun review(id: String): JSONObject? {
        if (id.toLongOrNull() == null) return null
        val file = reviewFile
        if (!file.isFile) return null
        return SQLiteDatabase.openDatabase(file.absolutePath, null, SQLiteDatabase.OPEN_READONLY).use { db ->
            db.rawQuery("SELECT ${REVIEW_COLUMNS.joinToString()} FROM wine_reviews WHERE id=?", arrayOf(id)).use { cursor ->
                if (!cursor.moveToFirst()) return@use null
                JSONObject().apply {
                    REVIEW_COLUMNS.forEachIndexed { i, key ->
                        put(key, when {
                            cursor.isNull(i) -> JSONObject.NULL
                            key == "id" || key == "points" -> cursor.getLong(i)
                            else -> cursor.getString(i)
                        })
                    }
                }
            }
        }
    }

    companion object {
        private val REVIEW_COLUMNS = listOf("id", "name", "winery", "country", "province", "variety", "points", "review_summary", "body", "tannin", "acidity")
    }
}
