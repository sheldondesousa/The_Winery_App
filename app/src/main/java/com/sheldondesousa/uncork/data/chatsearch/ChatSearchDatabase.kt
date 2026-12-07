package com.sheldondesousa.uncork.data.chatsearch

import android.content.Context
import android.database.sqlite.SQLiteDatabase
import android.util.Log
import com.sheldondesousa.uncork.model.ChatEmbeddingModel
import org.json.JSONObject
import java.io.File

/** Prefer the separately installed full index; the packaged grouped index remains a safe fallback. */
internal class ChatSearchDatabase(private val context: Context, private val preferFull: Boolean = true) {
    private var database: SQLiteDatabase? = null
    private var sources = ChatCurrentSources(context)
    var sourceTypes: Set<String> = emptySet()
        private set
    var recordCount: Int = 0
        private set
    val fullCoverage: Boolean get() = sourceTypes == ChatIndexManifest.fullTypes

    fun prepare(): Boolean {
        if (database != null) return true
        val folder = File(context.noBackupFilesDir, "chat-search").apply { mkdirs() }
        val fullFile = File(folder, FULL_DB_NAME)
        val fullManifest = File(folder, FULL_MANIFEST_NAME)
        if (preferFull && fullFile.isFile && fullManifest.isFile) {
            try {
                activate(fullFile, JSONObject(fullManifest.readText()), full = true)
                Log.i("ChatEmbeddings", "Full local Chat index ready: $recordCount records")
                return true
            } catch (error: Exception) {
                Log.w("ChatEmbeddings", "Full local index rejected; trying packaged grouped index.", error)
            }
        }
        val manifest = try {
            context.assets.open("chat_search_manifest.json").bufferedReader().use { JSONObject(it.readText()) }
        } catch (_: java.io.FileNotFoundException) { return false }
        ChatIndexManifest.validate(manifest, full = false)
        val file = File(folder, "chat_search.db")
        installAsset("chat_search.db", file, manifest.getString("sha256"))
        activate(file, manifest, full = false)
        return true
    }

    private fun activate(file: File, manifest: JSONObject, full: Boolean) {
        val expectedTypes = ChatIndexManifest.validate(manifest, full)
        check(file.length() == manifest.getLong("bytes") && ChatEmbeddingModel.sha256(file) == manifest.getString("sha256")) {
            "Chat index checksum/size mismatch"
        }
        val sourceHashes = manifest.getJSONObject("sources")
        for (asset in sourceHashes.keys()) {
            val hash = context.assets.open(asset).use { input ->
                val digest = java.security.MessageDigest.getInstance("SHA-256")
                val buffer = ByteArray(256 * 1024)
                while (true) { val n = input.read(buffer); if (n < 0) break; digest.update(buffer, 0, n) }
                digest.digest().joinToString("") { "%02x".format(it) }
            }
            check(hash == sourceHashes.getString(asset)) { "Chat index is stale for $asset" }
        }
        val opened = SQLiteDatabase.openDatabase(file.absolutePath, null, SQLiteDatabase.OPEN_READONLY)
        try {
            val metadata = opened.rawQuery("SELECT key,value FROM chat_search_meta", null).use { cursor ->
                buildMap { while (cursor.moveToNext()) put(cursor.getString(0), cursor.getString(1)) }
            }
            check(metadata["complete"] == "true" && metadata["model_sha256"] == ChatEmbeddingModel.SHA256 && metadata["dimensions"] == "768")
            val recordedHashes = JSONObject(metadata.getValue("sources"))
            check(recordedHashes.keys().asSequence().toSet() == sourceHashes.keys().asSequence().toSet())
            for (asset in sourceHashes.keys()) check(recordedHashes.getString(asset) == sourceHashes.getString(asset))
            val counts = opened.rawQuery("SELECT source_type,count(*) FROM chat_search_documents GROUP BY source_type", null).use { cursor ->
                buildMap { while (cursor.moveToNext()) put(cursor.getString(0), cursor.getInt(1)) }
            }
            check(counts.keys == expectedTypes && counts.values.sum() == manifest.getInt("records")) { "Chat source coverage mismatch" }
            if (full) {
                val localSources = File(context.noBackupFilesDir, "chat-full-sources")
                for (asset in sourceHashes.keys()) if (asset != "wine_reviews.db") {
                    installAsset(asset, File(localSources, asset), sourceHashes.getString(asset))
                }
                val reviews = File(context.noBackupFilesDir, "wine-reviews-chat-full/wine_reviews.db")
                check(reviews.isFile && ChatEmbeddingModel.sha256(reviews) == sourceHashes.getString("wine_reviews.db")) {
                    "Full Chat review source is missing or stale"
                }
                sources = ChatCurrentSources(context, localSources, reviews)
            } else sources = ChatCurrentSources(context)
            database = opened
            sourceTypes = counts.keys
            recordCount = counts.values.sum()
        } catch (error: Throwable) { opened.close(); throw error }
    }

    private fun installAsset(asset: String, destination: File, expectedHash: String) {
        if (destination.isFile && ChatEmbeddingModel.sha256(destination) == expectedHash) return
        destination.parentFile!!.mkdirs()
        val partial = File(destination.parentFile, destination.name + ".part")
        try {
            context.assets.open(asset).use { input -> partial.outputStream().use { input.copyTo(it) } }
            check(ChatEmbeddingModel.sha256(partial) == expectedHash) { "Source verification failed: $asset" }
            check(partial.renameTo(destination)) { "Could not install $asset" }
        } finally { partial.delete() }
    }

    companion object {
        const val FULL_DB_NAME = "chat_search_full.db"
        const val FULL_MANIFEST_NAME = "chat_search_full_manifest.json"
    }

    fun vocabulary(column: String): List<String> {
        require(column in setOf("country", "province", "sub_region", "grape", "winery"))
        return database!!.rawQuery("SELECT DISTINCT $column FROM chat_search_documents WHERE $column IS NOT NULL", null).use { cursor ->
            buildList { while (cursor.moveToNext()) add(cursor.getString(0)) }
        }
    }

    fun count(filters: ChatSearchFilters): Long {
        val (where, args) = filters.sql()
        return database!!.rawQuery("SELECT COUNT(*) FROM chat_search_documents WHERE $where", args).use { it.moveToFirst(); it.getLong(0) }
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

    /** Called only after currentRecord has verified the raw hit. Parent facts come from the same checksum-verified source file. */
    fun readableRecord(document: ChatSearchDocument, verified: JSONObject): JSONObject =
        if (document.sourceType == "production") sources.readableProduction(verified) else JSONObject(verified.toString())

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
