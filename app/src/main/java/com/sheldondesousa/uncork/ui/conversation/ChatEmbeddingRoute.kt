package com.sheldondesousa.uncork.ui.conversation

import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import com.sheldondesousa.uncork.model.ChatEmbeddingSearch

/** Launch setup prepares the model; Chat only exposes the experiment's comparison switch. */
@Composable
fun ChatEmbeddingRoute(
    search: ChatEmbeddingSearch,
    content: @Composable () -> Unit,
) {
    var enabled by remember(search) { mutableStateOf(search.enabled) }
    Column(Modifier.fillMaxSize()) {
        Column(Modifier.padding(horizontal = 16.dp, vertical = 4.dp)) {
            Text(if (!search.available) "Using current Chat matching — search database unavailable"
                else if (enabled) "Smarter matching is on for Chat" else "Using current Chat matching")
            TextButton(enabled = search.available, onClick = {
                enabled = !enabled
                search.enabled = enabled
            }) { Text(if (enabled) "Use current matching" else "Use smarter matching") }
        }
        Box(Modifier.weight(1f)) { content() }
    }
}
