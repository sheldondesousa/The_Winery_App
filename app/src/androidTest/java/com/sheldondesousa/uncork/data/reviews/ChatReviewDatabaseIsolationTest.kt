package com.sheldondesousa.uncork.data.reviews

import android.database.sqlite.SQLiteDatabase
import android.os.Build
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import kotlinx.coroutines.runBlocking
import org.junit.Assert.*
import org.junit.Assume.assumeTrue
import org.junit.Test
import org.junit.runner.RunWith
import java.io.File
import java.security.MessageDigest

@RunWith(AndroidJUnit4::class)
class ChatReviewDatabaseIsolationTest {
    @Test fun chatSubsetInstallsSeparatelyAndCannotReplaceAskDatabase() = runBlocking {
        assumeTrue(Build.FINGERPRINT.contains("generic") || Build.MODEL.contains("sdk_gphone"))
        val context = InstrumentationRegistry.getInstrumentation().targetContext
        val original = WineReviewDatabaseInstaller(context).ensureInstalled()
        val before = hash(original)
        val chat = WineReviewDatabaseInstaller(context, WineReviewDataset.ChatBalanced).ensureInstalled()
        assertNotEquals(original.absolutePath, chat.absolutePath)
        assertEquals(before, hash(original))
        SQLiteDatabase.openDatabase(original.absolutePath,null,SQLiteDatabase.OPEN_READONLY).use { db ->
            assertEquals(119030, count(db,"SELECT count(*) FROM wine_reviews"))
        }
        SQLiteDatabase.openDatabase(chat.absolutePath,null,SQLiteDatabase.OPEN_READONLY).use { db ->
            assertEquals(23881, count(db,"SELECT count(*) FROM wine_reviews"))
            assertEquals(62, count(db,"SELECT count(distinct variety) FROM wine_reviews"))
            assertEquals(1000, count(db,"SELECT max(n) FROM (SELECT count(*) n FROM wine_reviews GROUP BY variety)"))
            assertEquals(0, count(db,"SELECT count(*) FROM wine_reviews WHERE variety IN ('Syrah','Shiraz')"))
        }
        val askRepository = WineReviewRepository(context)
        val chatRepository = WineReviewRepository(context, WineReviewDataset.ChatBalanced)
        assertTrue(askRepository.find(WineReviewCriteria(variety = "Syrah")).isNotEmpty())
        assertTrue(chatRepository.find(WineReviewCriteria(variety = "Syrah")).isEmpty())
        assertTrue(chatRepository.find(WineReviewCriteria(variety = "Chardonnay")).isNotEmpty())
        assertTrue(chatRepository.findByKeywords("Chardonnay").isNotEmpty())
    }

    private fun count(db: SQLiteDatabase, sql: String): Int = db.rawQuery(sql,null).use { it.moveToFirst(); it.getInt(0) }
    private fun hash(file: File): String {
        val digest = MessageDigest.getInstance("SHA-256")
        file.inputStream().use { input ->
            val buffer = ByteArray(1024*1024)
            while (true) { val n=input.read(buffer); if(n<0) break; digest.update(buffer,0,n) }
        }
        return digest.digest().joinToString("") { "%02x".format(it) }
    }
}
