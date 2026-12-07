package com.sheldondesousa.uncork.data.reviews

import com.sheldondesousa.uncork.data.knowledge.TanninLevels
import android.content.Context
import android.database.DatabaseUtils
import android.database.sqlite.SQLiteDatabase
import java.io.File
import java.io.FileOutputStream
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.sync.Mutex
import kotlinx.coroutines.sync.withLock
import kotlinx.coroutines.withContext

class WineReviewDatabaseInstaller(
    context: Context,
    private val dataset: WineReviewDataset = WineReviewDataset.Original,
) {
    private val applicationContext = context.applicationContext
    private val installMutex = Mutex()
    private val databaseDirectory = File(applicationContext.noBackupFilesDir, dataset.directory)
    private val databaseFile = File(databaseDirectory, dataset.assetName)
    private val partialFile = File(databaseDirectory, "${dataset.assetName}.part")
    private var installedFile: File? = null

    suspend fun ensureInstalled(): File = withContext(Dispatchers.IO) {
        installMutex.withLock {
            installedFile?.takeIf(File::isFile)?.let { return@withLock it }
            if (databaseFile.isUsableWineReviewDatabase()) {
                // Pinned Chat assets are already normalized. Opening them read/write can
                // add Android locale metadata and change their verified file checksum.
                if (dataset.sha256 == null) {
                    standardizeTannin(databaseFile)
                    standardizeUnknownRegions(databaseFile)
                }
                installedFile = databaseFile
                return@withLock databaseFile
            }

            databaseDirectory.mkdirs()
            partialFile.delete()
            databaseFile.delete()

            applicationContext.assets.open(dataset.assetName).use { input ->
                FileOutputStream(partialFile).buffered(COPY_BUFFER_BYTES).use { output ->
                    input.copyTo(output, COPY_BUFFER_BYTES)
                }
            }

            check(partialFile.isUsableWineReviewDatabase()) {
                "${dataset.assetName} was copied but failed SQLite validation."
            }
            check(partialFile.renameTo(databaseFile)) {
                "${dataset.assetName} could not be moved into app storage."
            }
            databaseFile.also { installedFile = it }
        }
    }

    /** Refresh immutable reference data; Android's platform SQLite cannot rebuild the shipped FTS5 index. */
    private fun standardizeUnknownRegions(file: File) {
        val needsRefresh = SQLiteDatabase.openDatabase(file.absolutePath, null, SQLiteDatabase.OPEN_READONLY).use { db ->
            DatabaseUtils.longForQuery(db, "SELECT count(*) FROM wine_reviews WHERE lower(trim(province))='other'", null) > 0L
        }
        if (!needsRefresh) return
        applicationContext.assets.open(dataset.assetName).use { input ->
            FileOutputStream(partialFile).buffered(COPY_BUFFER_BYTES).use { output -> input.copyTo(output, COPY_BUFFER_BYTES) }
        }
        check(partialFile.isUsableWineReviewDatabase()) { "Cleaned review data failed validation." }
        SQLiteDatabase.openDatabase(partialFile.absolutePath, null, SQLiteDatabase.OPEN_READONLY).use { db ->
            check(DatabaseUtils.longForQuery(db, "SELECT count(*) FROM wine_reviews WHERE lower(trim(province))='other'", null) == 0L)
        }
        // Same directory: atomically replace only the bundled reference file, never user-owned data.
        check(partialFile.renameTo(file)) { "Could not activate cleaned review data." }
    }

    private fun standardizeTannin(file: File) {
        SQLiteDatabase.openDatabase(file.absolutePath, null, SQLiteDatabase.OPEN_READWRITE).use { db ->
            val hasOriginal = db.rawQuery("PRAGMA table_info(wine_reviews)", null).use { cursor ->
                var found = false
                while (cursor.moveToNext()) if (cursor.getString(1) == "tannin_original") found = true
                found
            }
            if (hasOriginal) return
            db.beginTransaction()
            try {
                db.execSQL("ALTER TABLE wine_reviews ADD COLUMN tannin_original TEXT")
                db.execSQL("UPDATE wine_reviews SET tannin_original=tannin")
                val values = mutableListOf<String?>()
                db.rawQuery("SELECT DISTINCT tannin_original FROM wine_reviews", null).use { cursor ->
                    while (cursor.moveToNext()) values += if (cursor.isNull(0)) null else cursor.getString(0)
                }
                values.forEach { value ->
                    db.execSQL("UPDATE wine_reviews SET tannin=? WHERE tannin_original IS ?", arrayOf(TanninLevels.normalize(value), value))
                }
                db.setTransactionSuccessful()
            } finally { db.endTransaction() }
        }
    }

    private fun File.isUsableWineReviewDatabase(): Boolean = isFile && runCatching {
        if (dataset.sha256 != null && sha256() != dataset.sha256) return@runCatching false
        SQLiteDatabase.openDatabase(absolutePath, null, SQLiteDatabase.OPEN_READONLY).use { database ->
            DatabaseUtils.longForQuery(database, REVIEW_COUNT_QUERY, null) == dataset.expectedCount
        }
    }.getOrDefault(false)

    private fun File.sha256(): String {
        val digest = java.security.MessageDigest.getInstance("SHA-256")
        inputStream().buffered().use { input ->
            val buffer = ByteArray(COPY_BUFFER_BYTES)
            while (true) {
                val count = input.read(buffer)
                if (count < 0) break
                digest.update(buffer, 0, count)
            }
        }
        return digest.digest().joinToString("") { "%02x".format(it) }
    }

    private companion object {
        const val COPY_BUFFER_BYTES = 1024 * 1024
        const val REVIEW_COUNT_QUERY = "SELECT COUNT(*) FROM wine_reviews"
    }
}
