package com.sheldondesousa.uncork.model

import android.content.Context
import android.util.AtomicFile
import org.json.JSONObject
import java.io.DataInputStream
import java.io.DataOutputStream
import java.io.File
import java.security.MessageDigest

/** Separate cache of routing examples only. Document indexes remain read-only and unchanged. */
internal class RouterExampleCache(context: Context) {
    private val context = context.applicationContext
    private val file = AtomicFile(File(context.noBackupFilesDir, "chat-router/examples.bin"))
    suspend fun load(embed: suspend (String) -> FloatArray): Map<String, List<FloatArray>> {
        val bytes = context.assets.open("router_examples.json").use { it.readBytes() }
        val key = MessageDigest.getInstance("SHA-256").digest(bytes).joinToString("") { "%02x".format(it) } + ":" + ChatEmbeddingModel.SHA256 + ":query-prefix-v1"
        val root = JSONObject(bytes.toString(Charsets.UTF_8)).getJSONArray("sources")
        val questions = linkedMapOf<String, List<String>>()
        for (i in 0 until root.length()) {
            val source = root.getJSONObject(i); val list = source.getJSONArray("questions")
            questions[source.getString("source_type")] = (0 until list.length()).map { list.getString(it) }
        }
        require(questions.keys == setOf("grape_profile", "regional_profile", "production", "wine_review", "winery"))
        require(questions.values.all { it.size >= 3 })
        try {
            DataInputStream(file.openRead().buffered()).use { input ->
                require(input.readUTF() == key)
                val cached = questions.mapValues { (_, texts) -> texts.map {
                    FloatArray(768) { input.readFloat() }.also { v -> require(v.all(Float::isFinite) && v.any { it != 0f }) }
                } }
                require(input.read() == -1)
                return cached
            }
        } catch (_: Exception) { /* Missing, changed or incomplete cache: regenerate examples only. */ }
        val vectors = linkedMapOf<String, List<FloatArray>>()
        for ((source, texts) in questions) {
            val values = mutableListOf<FloatArray>()
            for (text in texts) values += embed(text)
            vectors[source] = values
        }
        file.baseFile.parentFile!!.mkdirs()
        val output = file.startWrite()
        try {
            val data = DataOutputStream(output)
            data.writeUTF(key)
            vectors.values.flatten().forEach { vector -> require(vector.size == 768); vector.forEach(data::writeFloat) }
            data.flush(); file.finishWrite(output)
        } catch (error: Throwable) { file.failWrite(output); throw error }
        return vectors
    }
}
