package uz.focusguard.ui

import android.content.Intent
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import uz.focusguard.FocusApp
import uz.focusguard.service.SleepStore
import uz.focusguard.service.SleepVoice

private fun hm(m: Int) = "%02d:%02d".format(m / 60, m % 60)

@Composable
fun SleepCard() {
    val context = LocalContext.current
    val app = context.applicationContext as FocusApp
    val store = remember { SleepStore(context) }
    val voice = remember { SleepVoice(context) }
    DisposableEffect(Unit) { onDispose { voice.stop() } }

    var enabled by remember { mutableStateOf(store.enabled) }
    var start by remember { mutableIntStateOf(store.start) }
    var end by remember { mutableIntStateOf(store.end) }
    var text by remember { mutableStateOf(store.text) }
    var hasAudio by remember { mutableStateOf(store.audio.exists()) }
    var picking by remember { mutableStateOf<Boolean?>(null) } // true = boshlanish
    var choosing by remember { mutableStateOf(false) }

    val pickAudio = rememberLauncherForActivityResult(ActivityResultContracts.OpenDocument()) { uri ->
        if (uri != null) runCatching {
            context.contentResolver.openInputStream(uri)!!.use { input -> store.audio.outputStream().use { input.copyTo(it) } }
            hasAudio = true
        }
    }

    Card(Modifier.fillMaxWidth()) {
        Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
            Row(verticalAlignment = Alignment.CenterVertically) {
                Text("Uyqu rejimi", style = MaterialTheme.typography.titleMedium, modifier = Modifier.weight(1f))
                Switch(enabled, { enabled = it; store.enabled = it })
            }
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                OutlinedButton(onClick = { picking = true }) { Text("Boshlanish ${hm(start)}") }
                OutlinedButton(onClick = { picking = false }) { Text("Tugash ${hm(end)}") }
            }
            OutlinedButton(onClick = { choosing = true }) { Text("Tunda yopiladigan ilovalar") }
            OutlinedTextField(text, { text = it; store.text = it }, label = { Text("Ovozli xabar matni") }, modifier = Modifier.fillMaxWidth())
            Text(if (hasAudio) "Ovoz: tanlangan audio fayl" else "Ovoz: telefonning nutq sintezi", style = MaterialTheme.typography.bodySmall)
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                OutlinedButton(onClick = { app.skipLockOnce = true; pickAudio.launch(arrayOf("audio/*")) }) { Text("Audio tanlash") }
                OutlinedButton(onClick = { voice.play() }) { Text("Eshitish") }
            }
            if (hasAudio) TextButton(onClick = { voice.stop(); store.audio.delete(); hasAudio = false }) { Text("Audioni olib tashlash") }
        }
    }

    picking?.let { isStart ->
        val initial = if (isStart) start else end
        val state = rememberTimePickerState(initial / 60, initial % 60, true)
        AlertDialog(
            onDismissRequest = { picking = null },
            confirmButton = {
                TextButton(onClick = {
                    val value = state.hour * 60 + state.minute
                    if (isStart) { start = value; store.start = value } else { end = value; store.end = value }
                    picking = null
                }) { Text("Saqlash") }
            },
            text = { TimePicker(state) }
        )
    }

    if (choosing) {
        var selected by remember { mutableStateOf(store.apps) }
        var apps by remember { mutableStateOf<List<Pair<String, String>>>(emptyList()) }
        LaunchedEffect(Unit) {
            apps = withContext(Dispatchers.IO) {
                val pm = context.packageManager
                pm.queryIntentActivities(Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_LAUNCHER), 0)
                    .map { it.activityInfo }
                    .distinctBy { it.packageName }
                    .filter { it.packageName != context.packageName }
                    .map { it.packageName to it.loadLabel(pm).toString() }
                    .sortedBy { it.second.lowercase() }
            }
        }
        AlertDialog(
            onDismissRequest = { choosing = false },
            title = { Text("Tunda yopiladigan ilovalar") },
            text = {
                LazyColumn {
                    items(apps, key = { it.first }) { (pkg, label) ->
                        Row(verticalAlignment = Alignment.CenterVertically) {
                            Checkbox(pkg in selected, { on ->
                                selected = if (on) selected + pkg else selected - pkg
                                store.apps = selected
                            })
                            Text(label)
                        }
                    }
                }
            },
            confirmButton = { TextButton(onClick = { choosing = false }) { Text("Tayyor") } }
        )
    }
}
