package com.sheldondesousa.uncork.eval

import android.content.Context
import android.os.SystemClock
import com.sheldondesousa.uncork.BuildConfig
import com.sheldondesousa.uncork.model.GemmaConversationResponder
import com.sheldondesousa.uncork.model.ModelFileManager
import com.sheldondesousa.uncork.ui.conversation.WineSuggestion
import org.json.JSONObject
import java.io.File

/**
 * Runs each conversation of the multi-turn test as one chat: the bottle is opened once and its five questions are asked in
 * order, so every answer is written with the earlier turns in the history. Expected answers are output metadata only.
 */
internal object MultiTurnEvalRunner {
    private const val ASSET = "multi_turn_50.json"

    suspend fun run(context: Context, bottle: BottleAskEvalRunner.BottleFactory, onProgress: (EvalProgress) -> Unit): File {
        check(BuildConfig.DEBUG) { "Evaluation is available only in debug builds." }
        val bytes = context.assets.open("eval/$ASSET").use { it.readBytes() }
        val set = JSONObject(bytes.toString(Charsets.UTF_8))
        val chats = set.getJSONArray("chats")
        val manager = ModelFileManager(context.applicationContext)
        check(manager.isModelReady()) { "The on-device model isn't downloaded yet." }
        val directory = File(context.getExternalFilesDir(null), "eval/multi-turn-50-${System.currentTimeMillis()}").apply { mkdirs() }
        val output = File(directory, "multi-turn-50-run1.jsonl")
        val total = (0 until chats.length()).sumOf { chats.getJSONObject(it).getJSONArray("turns").length() }
        var done = 0
        GemmaConversationResponder(context.applicationContext, manager.modelFile).use { responder ->
            responder.prepare()
            for (c in 0 until chats.length()) {
                val chat = chats.getJSONObject(c)
                val selected = chat.getJSONObject("bottle")
                val wine = WineSuggestion(name = selected.getString("name"), variety = selected.getString("variety"),
                    country = selected.getString("country"), province = selected.getString("province"))
                var recorder: BottleAskEvalRunner.RecordingExtras? = null
                var bottleFacts = ""
                val discussion = bottle.start(responder, wine, { BottleAskEvalRunner.RecordingExtras(it).also { value -> recorder = value } }, { bottleFacts = it })
                try {
                    discussion.warmUp()
                    val turns = chat.getJSONArray("turns")
                    for (t in 0 until turns.length()) {
                        val turn = turns.getJSONObject(t)
                        recorder?.lookup = null
                        val start = SystemClock.elapsedRealtime()
                        val reply = discussion.replyToUpdates(turn.getString("question")) { }.text
                        val route = responder.lastRoute.orEmpty()
                        val audit = responder.lastWineReplyAudit
                        val expectedRoute = turn.getString("expected_route")
                        val outputSource = audit?.outputSource ?: if (route == "KOTLIN_REFUSAL") "KOTLIN_LOOKUP_REFUSAL" else "KOTLIN_DIRECT"
                        val shownByGemma = outputSource == "GEMMA" || outputSource == "GEMMA_TIDIED"
                        val routeMatches = route == expectedRoute
                        val sourceMatches = if (expectedRoute == "WINE_DISCUSSION") shownByGemma else !shownByGemma
                        val exact = turn.getString("grading") == "exact"
                        output.appendText(JSONObject(turn.toString())
                            .put("chat_id", chat.getString("id")).put("bottle", selected)
                            .put("dataset_sha256", sha256(bytes))
                            .put("actual_answer", reply).put("actual_route", route).put("route_matches", routeMatches)
                            .put("shown_by", if (shownByGemma) "GEMMA" else "KOTLIN").put("source_matches", sourceMatches)
                            .put("status", if (!routeMatches || !sourceMatches) "FAIL" else if (!exact) "REVIEW" else if (reply == turn.getString("expected_answer")) "PASS" else "FAIL")
                            .put("retrieved_context", recorder?.lookup?.context ?: JSONObject.NULL)
                            .put("kotlin_refusal", recorder?.lookup?.refusal ?: JSONObject.NULL)
                            .put("lookup_outcome", recorder?.lookup?.outcome?.name ?: "NOT_LOOKED_UP")
                            .put("output_source", outputSource).put("gemma_answer", audit?.lastModelText ?: JSONObject.NULL)
                            .put("bottle_facts", if (t == 0) bottleFacts else JSONObject.NULL)
                            .put("app_version", BuildConfig.VERSION_NAME).put("elapsed_ms", SystemClock.elapsedRealtime() - start)
                            .toString() + "\n")
                        done++
                        onProgress(EvalProgress(done, total, "${chat.getString("id")} turn ${t + 1}"))
                    }
                } finally {
                    discussion.close()
                }
            }
        }
        return output
    }

    private fun sha256(bytes: ByteArray): String = java.security.MessageDigest.getInstance("SHA-256")
        .digest(bytes).joinToString("") { "%02x".format(it) }
}
