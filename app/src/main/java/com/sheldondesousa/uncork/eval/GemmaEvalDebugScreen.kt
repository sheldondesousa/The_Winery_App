package com.sheldondesousa.uncork.eval

import android.app.Activity
import android.content.ContextWrapper
import android.content.Intent
import android.view.WindowManager
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.navigationBarsPadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.material3.Button
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import androidx.core.content.FileProvider
import com.sheldondesousa.uncork.BuildConfig
import com.sheldondesousa.uncork.model.GemmaConversationResponder
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Job
import kotlinx.coroutines.launch
import java.io.File

private sealed interface EvalRunState {
    data object Idle : EvalRunState
    data class Running(val completed: Int, val total: Int, val lastCaseId: String) : EvalRunState
    data class Done(val file: File) : EvalRunState
    data class Failed(val message: String) : EvalRunState
}

/**
 * Debug-only screen for bottle ASK and retained card evaluations. Reports progress. Only ever reachable when [BuildConfig.DEBUG] is true — see
 * [com.sheldondesousa.uncork.ui.landing.LandingRoute]'s debug entry point.
 */
@Composable
internal fun GemmaEvalDebugScreen(onBack: () -> Unit,
    bottle: BottleAskEvalRunner.BottleFactory? = null,
) {
    check(BuildConfig.DEBUG) { "GemmaEvalDebugScreen must never be reachable in a release build." }
    val context = LocalContext.current
    val scope = rememberCoroutineScope()
    var state by remember { mutableStateOf<EvalRunState>(EvalRunState.Idle) }
    val stage1Controller = remember { EvalRunController() }
    var stage1Job by remember { mutableStateOf<Job?>(null) }
    var stage1Paused by remember { mutableStateOf(false) }

    // A 150-generation run easily outlasts the screen timeout. Once the screen sleeps (or the
    // app is switched away from), Android freezes this process entirely — not a crash, every
    // thread including this coroutine just pauses — until it's foregrounded again. Keeping the
    // screen on for the run's duration is what actually prevents that; it does NOT survive the
    // user manually locking the phone (e.g. pressing the power button) or switching apps.
    val isRunning = state is EvalRunState.Running
    DisposableEffect(isRunning) {
        val activity = context.findActivity()
        if (isRunning) activity?.window?.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
        onDispose {
            activity?.window?.clearFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
        }
    }

    Column(
        modifier = Modifier
            .fillMaxSize()
            .statusBarsPadding()
            .navigationBarsPadding()
            .padding(24.dp),
        verticalArrangement = Arrangement.spacedBy(16.dp),
    ) {
        Text("Gemma Eval Runner", style = MaterialTheme.typography.headlineSmall)
        Text(
            "Run one of the three 200-question baseline ASK tests.",
            style = MaterialTheme.typography.bodyMedium,
        )

        when (val current = state) {
            is EvalRunState.Idle -> Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                // Sampling comparison on 200 of the baseline (v7) questions. Top-p stays at the app's 0.85; temperature and top-k rise together.
                if (bottle != null) {
                    listOf(
                        listOf("Baseline (current app settings)", 0.35, 30, 0.85),
                        listOf("Test A", 0.50, 20, 0.85),
                        listOf("Test B", 1.0, 40, 0.85),
                    ).forEach { row ->
                        val label = row[0] as String
                        val temperature = row[1] as Double
                        val topK = row[2] as Int
                        val topP = row[3] as Double
                        Button(onClick = {
                            state = EvalRunState.Running(0, 200, "ASK7")
                            stage1Job = scope.launch {
                                runCatching {
                                    val sampler = GemmaConversationResponder.Companion.SamplerOverride(
                                        topK = topK, topP = topP, temperature = temperature)
                                    BottleAskEvalRunner.runOnce(context, bottle, "bottle_ask_v7_200.json", sampler, "-t${(temperature * 100).toInt()}-k$topK-p${(topP * 100).toInt()}") { progress ->
                                        state = EvalRunState.Running(progress.completed, progress.total, progress.lastCaseId)
                                    }
                                }.onSuccess { file -> state = EvalRunState.Done(file) }
                                    .onFailure { error -> state = EvalRunState.Failed(error.message ?: error.javaClass.simpleName) }
                            }
                        }) { Text("$label: baseline ASK v7, 200 questions, temperature $temperature, top-k $topK, top-p $topP") }
                    }
                }
            }

            is EvalRunState.Running -> Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                Text(
                    if (current.total > 0) {
                        "${if (stage1Paused) "Paused" else "Running"} ${current.completed} / ${current.total} — last: ${current.lastCaseId}"
                    } else {
                        "Loading test set and preparing model…"
                    },
                    style = MaterialTheme.typography.bodyMedium,
                )
                if (stage1Job != null) {
                    if (!current.lastCaseId.startsWith("ASK") && current.total != 100) Button(onClick = {
                        stage1Paused = !stage1Paused
                        stage1Controller.paused = stage1Paused
                    }) { Text(if (stage1Paused) "Resume" else "Pause after this case") }
                    TextButton(onClick = { stage1Job?.cancel() }) { Text("Cancel run") }
                }
            }

            is EvalRunState.Done -> Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                Text("Done. Wrote:\n${current.file.absolutePath}", style = MaterialTheme.typography.bodySmall)
                Button(onClick = { shareEvalResult(context, current.file) }) { Text("Share results file") }
                TextButton(onClick = { state = EvalRunState.Idle }) { Text("Run again") }
            }

            is EvalRunState.Failed -> Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                Text("Failed: ${current.message}", style = MaterialTheme.typography.bodyMedium)
                TextButton(onClick = { state = EvalRunState.Idle }) { Text("Try again") }
            }
        }

        TextButton(onClick = onBack) { Text("Back") }
    }
}

private tailrec fun android.content.Context.findActivity(): Activity? = when (this) {
    is Activity -> this
    is ContextWrapper -> baseContext.findActivity()
    else -> null
}

private fun shareEvalResult(context: android.content.Context, file: File) {
    val uri = FileProvider.getUriForFile(context, "${context.packageName}.evalfileprovider", file)
    val intent = Intent(Intent.ACTION_SEND).apply {
        type = "application/json"
        putExtra(Intent.EXTRA_STREAM, uri)
        addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
    }
    context.startActivity(Intent.createChooser(intent, "Share eval results"))
}
