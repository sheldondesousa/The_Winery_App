package com.sheldondesousa.uncork.ui.conversation

import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.AlertDialog
import com.sheldondesousa.uncork.BuildConfig
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.sheldondesousa.uncork.model.ChatEmbeddingSearch
import com.sheldondesousa.uncork.ui.theme.InkSubtle
import com.sheldondesousa.uncork.ui.theme.Wine

/** Inside Chat's existing header/inset layout, never above the status-bar safe area. */
@Composable
fun ChatEmbeddingControls(search: ChatEmbeddingSearch) {
    var enabled by remember(search) { mutableStateOf(search.enabled) }
    Column {
    Row(
        modifier = Modifier.fillMaxWidth().padding(horizontal = 22.dp, vertical = 4.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        Text(
            text = if (!search.available) "Knowledge matching unavailable"
                else if (enabled && search.fullCoverage) "Full knowledge matching is on"
                else if (enabled) "Knowledge matching is on" else "Using current matching",
            modifier = Modifier.weight(1f).padding(end = 8.dp),
            color = InkSubtle,
            fontSize = 12.sp,
            lineHeight = 16.sp,
        )
        TextButton(
            enabled = search.available,
            onClick = { enabled = !enabled; search.enabled = enabled },
            contentPadding = PaddingValues(horizontal = 8.dp, vertical = 4.dp),
        ) {
            Text(if (enabled) "Use current matching" else "Use knowledge matching", color = Wine, fontSize = 12.sp)
        }
    }
    if (BuildConfig.DEBUG) {
        var showDetails by remember { mutableStateOf(false) }
        var details by remember { mutableStateOf("") }
        var llm by remember(search) { mutableStateOf(search.useLlmRouting) }
        Row {
            TextButton(onClick = { details = search.routingDebugText(); showDetails = true }) { Text("Search details", fontSize = 11.sp) }
            TextButton(onClick = { llm = !llm; search.useLlmRouting = llm }) {
                Text(if (llm) "Use embedding router" else "Use Gemma routing", fontSize = 11.sp)
            }
        }
        if (showDetails) AlertDialog(onDismissRequest = { showDetails = false },
            title = { Text(if (llm) "Gemma routing" else "Embedding routing") },
            text = { Text(details, fontSize = 11.sp, modifier = Modifier.heightIn(max = 480.dp).verticalScroll(rememberScrollState())) },
            confirmButton = { TextButton(onClick = { showDetails = false }) { Text("Close") } },
            dismissButton = { TextButton(onClick = { details = search.routingDebugText() }) { Text("Refresh") } })
    }
    }

}
