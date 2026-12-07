package com.sheldondesousa.uncork.model

import android.content.Context
import android.util.Log
import com.sheldondesousa.uncork.BuildConfig
import org.json.JSONObject
import java.io.File

/** Local debug-only trace. Never uploads questions, records or timing information. */
internal class ChatRoutingDebugLog(context: Context) {
    private val file = File(context.filesDir, "chat-routing-debug.jsonl")
    @Synchronized fun record(turn: JSONObject) {
        if (!BuildConfig.DEBUG) return
        turn.put("timestamp_ms", System.currentTimeMillis())
        val previous = if (file.isFile) file.readLines().takeLast(29) else emptyList()
        file.writeText((previous + turn.toString()).joinToString("\n", postfix = "\n"))
        Log.d("ChatRouter", turn.toString())
    }
    @Synchronized fun text(): String {
        if (!BuildConfig.DEBUG || !file.isFile) return "No routing turns recorded yet."
        val rows = file.readLines().mapNotNull { runCatching { JSONObject(it) }.getOrNull() }
        val embedding = rows.filter { it.optString("mode") == "embedding" && it.has("routing_ms") }
        val mean = embedding.map { it.getLong("routing_ms") }.takeIf { it.isNotEmpty() }?.average()
        return "Embedding routing average: ${mean?.let { "%.0f ms over ${embedding.size} turns" } ?: "not measured"}\nRewrite time is reported separately.\n\n" + rows.reversed().joinToString("\n\n") { it.toString(2) }
    }
}
