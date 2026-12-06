package com.sheldondesousa.uncork.data.chatsearch

import android.content.Context
import android.database.sqlite.SQLiteDatabase
import com.sheldondesousa.uncork.model.ChatEmbeddingModel
import org.json.JSONObject
import java.io.File

/** Installs only a complete precomputed asset. No document embedding or database generation on-device. */
internal class ChatSearchDatabase(private val context: Context) {
    private var database: SQLiteDatabase? = null
    private val sources = ChatCurrentSources(context)

    fun prepare(): Boolean {
        if (database != null) return true
        val manifest = try {
            context.assets.open("chat_search_manifest.json").bufferedReader().use { JSONObject(it.readText()) }
        } catch (_: java.io.FileNotFoundException) { return false }
        val included = manifest.getJSONArray("source_types")
        check((0 until included.length()).map { included.getString(it) }.toSet() == setOf("grape_profile", "regional_profile", "production"))
        check(manifest.getBoolean("complete")) { "Chat search asset is incomplete" }
        check(manifest.getString("model_sha256") == ChatEmbeddingModel.SHA256 && manifest.getInt("dimensions") == 768)
        val sourceHashes = manifest.getJSONObject("sources")
        for (asset in sourceHashes.keys()) {
            val actual = context.assets.open(asset).use { input ->
                val digest = java.security.MessageDigest.getInstance("SHA-256")
                val buffer = ByteArray(256 * 1024)
                while (true) { val count = input.read(buffer); if (count < 0) break; digest.update(buffer, 0, count) }
                digest.digest().joinToString("") { "%02x".format(it) }
            }
            check(actual == sourceHashes.getString(asset)) { "Chat search asset is stale for $asset; rebuild it before release" }
        }
        val file = File(context.noBackupFilesDir, "chat-search/chat_search.db")
        file.parentFile!!.mkdirs()
        val expectedHash = manifest.getString("sha256")
        if (!file.isFile || file.length() != manifest.getLong("bytes") || ChatEmbeddingModel.sha256(file) != expectedHash) {
            val partial = File(file.parentFile, "chat_search.db.part")
            try {
                context.assets.open("chat_search.db").use { input -> partial.outputStream().use { input.copyTo(it) } }
                check(partial.length() == manifest.getLong("bytes") && ChatEmbeddingModel.sha256(partial) == expectedHash)
                check(partial.renameTo(file)) { "Could not install Chat search asset" }
            } finally { partial.delete() }
        }
        val opened = SQLiteDatabase.openDatabase(file.absolutePath, null, SQLiteDatabase.OPEN_READONLY)
        try {
            opened.rawQuery("SELECT value FROM chat_search_meta WHERE key='complete'", null).use {
                check(it.moveToFirst() && it.getString(0) == "true")
            }
            database = opened
        } catch (error: Throwable) { opened.close(); throw error }
        return true
    }

    fun vocabulary(column: String): List<String> {
        require(column in setOf("country", "province", "sub_region", "grape"))
        return database!!.rawQuery("SELECT DISTINCT $column FROM chat_search_documents WHERE $column IS NOT NULL", null).use { cursor ->
            buildList { while (cursor.moveToNext()) add(cursor.getString(0)) }
        }
    }

    fun scan(filters: ChatSearchFilters, visit: (ChatSearchDocument, FloatArray, String) -> Unit) {
        val (where, args) = filters.sql()
        database!!.rawQuery("SELECT * FROM chat_search_documents WHERE embedding_model=? AND ($where)",
            arrayOf(ChatEmbeddingModel.SHA256) + args).use { cursor ->
            fun field(name: String): String? = cursor.getColumnIndexOrThrow(name).let { if (cursor.isNull(it)) null else cursor.getString(it) }
            while (cursor.moveToNext()) {
                val vector = ChatVectorCodec.decode(cursor.getBlob(cursor.getColumnIndexOrThrow("embedding"))) ?: continue
                visit(ChatSearchDocument(field("id")!!, field("source_type")!!, field("source_record_id")!!,
                    field("wine_name"), field("winery"), field("grape"), field("country"), field("province"), field("sub_region"),
                    field("rating")?.toInt(), field("search_text")!!), vector, field("source_hash")!!)
            }
        }
    }

    fun currentRecord(document: ChatSearchDocument, expectedHash: String): JSONObject? {
        val current = sources.resolve(document.sourceType, document.sourceRecordId) ?: return null
        return current.takeIf { ChatSourceFingerprint.of(it) == expectedHash && metadataMatches(document, it) }
    }

    private fun metadataMatches(document: ChatSearchDocument, row: JSONObject): Boolean {
        fun field(key: String): String? = if (row.isNull(key)) null else row.optString(key).takeIf {
            com.sheldondesousa.uncork.data.knowledge.MissingData.isKnown(it)
        }
        val country = field("country")
        return when (document.sourceType) {
            "wine_review" -> document.country == country && document.province == field("province") &&
                document.wineName == field("name") && document.winery == field("winery") && document.grape == field("variety") &&
                document.subRegion == null && document.rating == if (row.isNull("points")) null else row.getInt("points")
            "regional_profile" -> document.country == country && document.province == field("province") &&
                document.grape == field("variety") && document.subRegion == null && document.rating == null
            "winery" -> document.country == country && document.province == field("region") &&
                document.subRegion == field("sub_region") && document.winery == field("winery") && document.rating == null
            "grape_profile" -> document.grape == field("grape") && document.country == null && document.province == null &&
                document.subRegion == null && document.rating == null
            "production" -> {
                val path = sources.productionPath(row.getString("grape"), row.getJSONObject("record").getString("place"))
                path != null && document.country == country && document.grape == field("grape") &&
                    document.province == path.getOrNull(1) && document.subRegion == path.getOrNull(2) && document.rating == null
            }
            else -> false
        }
    }
}
