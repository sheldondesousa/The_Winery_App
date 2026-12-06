package com.sheldondesousa.uncork.model

import android.content.Context
import android.os.StatFs
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.currentCoroutineContext
import kotlinx.coroutines.ensureActive
import kotlinx.coroutines.sync.Mutex
import kotlinx.coroutines.sync.withLock
import kotlinx.coroutines.withContext
import java.io.File
import java.net.HttpURLConnection
import java.net.URL
import java.security.MessageDigest

/** Separate download: never replaces the reply model used by Chat and Ask. */
class ChatEmbeddingModel(context: Context) {
    private val directory = File(context.filesDir, "chat-embeddings")
    val file = File(directory, NAME)
    private val mutex = Mutex()

    suspend fun isReady(): Boolean = withContext(Dispatchers.IO) {
        file.isFile && file.length() == SIZE && sha256(file) == SHA256
    }

    suspend fun download(onProgress: suspend (Float) -> Unit) = withContext(Dispatchers.IO) {
        mutex.withLock {
            if (isReady()) return@withLock
            directory.mkdirs()
            check(StatFs(directory.absolutePath).availableBytes >= SIZE + 100_000_000L) {
                "Free at least 265 MB of storage, then try again."
            }
            val partial = File(directory, "$NAME.part")
            val connection = URL(URL_STRING).openConnection() as HttpURLConnection
            try {
                connection.connectTimeout = 30_000
                connection.readTimeout = 60_000
                check(connection.responseCode == 200) { "The Chat matching download failed. Please try again." }
                connection.inputStream.use { input ->
                    partial.outputStream().buffered().use { output ->
                        val buffer = ByteArray(256 * 1024)
                        var total = 0L
                        var lastPercent = -1
                        while (true) {
                            currentCoroutineContext().ensureActive()
                            val count = input.read(buffer)
                            if (count < 0) break
                            total += count
                            check(total <= SIZE) { "The Chat matching download was larger than expected." }
                            output.write(buffer, 0, count)
                            val percent = (total * 100 / SIZE).toInt()
                            if (percent != lastPercent) {
                                lastPercent = percent
                                onProgress(total.toFloat() / SIZE)
                            }
                        }
                    }
                }
                check(partial.length() == SIZE && sha256(partial) == SHA256) {
                    "The Chat matching download could not be verified. Please try again."
                }
                check(partial.renameTo(file)) { "The Chat matching model could not be saved." }
            } finally {
                connection.disconnect()
                partial.delete()
            }
        }
    }

    companion object {
        const val NAME = "embeddinggemma-2-text-270m.litertlm"
        const val SHA256 = "2d079ee2f6f066b1f368e8d7c819f55214eaef1d0513b312321901f30ab286fb"
        const val SIZE = 164626432L
        private const val REVISION = "9be6e8b90982095dc05c2bd162e4b954ee4dbac7"
        private const val URL_STRING = "https://huggingface.co/litert-community/embeddinggemma-2-text-270m-litert-lm/resolve/$REVISION/$NAME"

        internal fun sha256(file: File): String {
            val digest = MessageDigest.getInstance("SHA-256")
            file.inputStream().buffered().use { input ->
                val buffer = ByteArray(256 * 1024)
                while (true) {
                    val count = input.read(buffer)
                    if (count < 0) break
                    digest.update(buffer, 0, count)
                }
            }
            return digest.digest().joinToString("") { "%02x".format(it) }
        }
    }
}
