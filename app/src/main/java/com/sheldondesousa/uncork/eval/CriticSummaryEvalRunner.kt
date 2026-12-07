package com.sheldondesousa.uncork.eval

import android.content.Context
import android.os.SystemClock
import com.sheldondesousa.uncork.BuildConfig
import com.sheldondesousa.uncork.data.reviews.BottleReviews
import com.sheldondesousa.uncork.model.GemmaConversationResponder
import com.sheldondesousa.uncork.model.ModelFileManager
import com.sheldondesousa.uncork.ui.conversation.WineSuggestion
import org.json.JSONObject
import java.io.File

/** Sends each bottle's critic reviews through the production summary path. Expected text is output metadata only, never model input. */
internal object CriticSummaryEvalRunner {
    private const val ASSET = "critic_review_summary.json"

    suspend fun run(context: Context, onProgress: (EvalProgress) -> Unit): File {
        check(BuildConfig.DEBUG) { "Evaluation is available only in debug builds." }
        val set = JSONObject(context.assets.open("eval/$ASSET").use { it.readBytes() }.toString(Charsets.UTF_8))
        val cases = set.getJSONArray("cases")
        val manager = ModelFileManager(context.applicationContext)
        check(manager.isModelReady()) { "The on-device model isn't downloaded yet." }
        val directory = File(context.getExternalFilesDir(null), "eval/critic-review-summary-${System.currentTimeMillis()}").apply { mkdirs() }
        val output = File(directory, "critic-review-summary-run1.jsonl")
        GemmaConversationResponder(context.applicationContext, manager.modelFile).use { responder ->
            responder.prepare()
            for (index in 0 until cases.length()) {
                val case = cases.getJSONObject(index)
                val bottle = case.getJSONObject("bottle")
                val reviews = case.getJSONArray("reviews").let { array -> (0 until array.length()).map { array.getString(it) } }
                val stored = reviews.mapIndexed { i, text -> "Review ${i + 1}: $text" }.joinToString(" || ")
                val wine = WineSuggestion(name = bottle.getString("name"), variety = bottle.getString("variety"),
                    country = bottle.getString("country"), province = bottle.getString("province"), reviewSummary = stored)
                // The screen only asks Gemma when the bottle has two or more reviews; with one it shows the review as stored.
                val appCallsGemma = BottleReviews.split(stored).size >= 2
                responder.lastCriticSummaryRequest = null
                val start = SystemClock.elapsedRealtime()
                val summary = if (appCallsGemma) responder.summarizeCriticReviews(wine) else null
                output.appendText(JSONObject(case.toString())
                    .put("app_calls_gemma", appCallsGemma)
                    .put("request_sent", responder.lastCriticSummaryRequest ?: JSONObject.NULL)
                    .put("actual_answer", summary ?: JSONObject.NULL)
                    .put("word_count", summary?.trim()?.split(Regex("\\s+"))?.size ?: JSONObject.NULL)
                    .put("app_version", BuildConfig.VERSION_NAME)
                    .put("elapsed_ms", SystemClock.elapsedRealtime() - start)
                    .toString() + "\n")
                onProgress(EvalProgress(index + 1, cases.length(), case.getString("id")))
            }
        }
        return output
    }
}
