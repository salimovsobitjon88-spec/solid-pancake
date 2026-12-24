package uz.focusguard.ui

import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import kotlinx.coroutines.delay
import uz.focusguard.extra.Study

@Composable
fun StudyButton() {
    val context = LocalContext.current
    var left by remember { mutableLongStateOf(Study.leftMs(context)) }
    var asking by remember { mutableStateOf(false) }
    LaunchedEffect(Unit) { while (true) { left = Study.leftMs(context); delay(1000) } }

    Button(onClick = { asking = true }, enabled = left == 0L, modifier = Modifier.fillMaxWidth().height(64.dp)) {
        Text(if (left > 0) "Dars davom etyapti: ${clockText(left)}" else "Men dars qilyapman", style = MaterialTheme.typography.titleMedium)
    }
    if (asking) AlertDialog(
        onDismissRequest = { asking = false },
        title = { Text("1 soatlik dars") },
        text = { Text("YouTube va Instagram 1 soat ochilmaydi. Bekor qilib bo'lmaydi.") },
        confirmButton = { TextButton(onClick = { Study.start(context); left = Study.leftMs(context); asking = false }) { Text("Boshlash") } },
        dismissButton = { TextButton(onClick = { asking = false }) { Text("Yo'q") } }
    )
}
