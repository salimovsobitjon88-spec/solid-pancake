@file:OptIn(ExperimentalMaterial3Api::class)

package uz.focusguard.ui

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Add
import androidx.compose.material.icons.filled.Delete
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.lifecycle.viewmodel.compose.viewModel
import uz.focusguard.data.TaskEntity
import uz.focusguard.vm.PlanViewModel
import java.time.LocalDate
import java.time.LocalTime

@Composable
fun PlanScreen(vm: PlanViewModel = viewModel()) {
    val tasks by vm.tasks.collectAsStateWithLifecycle()
    var adding by remember { mutableStateOf(false) }
    val today = LocalDate.now().toString()

    Box(Modifier.fillMaxSize()) {
        LazyColumn(Modifier.fillMaxSize().padding(horizontal = 16.dp), contentPadding = PaddingValues(bottom = 88.dp)) {
            item { Text("Reja va budilnik", style = MaterialTheme.typography.headlineSmall, modifier = Modifier.padding(vertical = 8.dp)) }
            items(tasks, key = { it.id }) { t ->
                val done = if (t.daily) t.doneDay == today else t.doneDay != null
                Row(Modifier.fillMaxWidth().padding(vertical = 4.dp), verticalAlignment = Alignment.CenterVertically) {
                    Checkbox(done, { vm.save(t.copy(doneDay = if (it) today else null)) })
                    Column(Modifier.weight(1f)) {
                        Text(t.title)
                        Text(
                            (if (t.daily) "Har kuni " + dateTime(t.timeMillis).takeLast(5) else dateTime(t.timeMillis)) +
                                (if (t.alarm) " • budilnik" else ""),
                            style = MaterialTheme.typography.bodySmall
                        )
                    }
                    IconButton(onClick = { vm.delete(t) }) { Icon(Icons.Default.Delete, "O'chirish") }
                }
            }
        }
        FloatingActionButton(onClick = { adding = true }, Modifier.align(Alignment.BottomEnd).padding(16.dp)) {
            Icon(Icons.Default.Add, "Qo'shish")
        }
    }
    if (adding) AddTask(onDismiss = { adding = false }) { vm.save(it); adding = false }
}

@Composable
private fun AddTask(onDismiss: () -> Unit, onSave: (TaskEntity) -> Unit) {
    var title by remember { mutableStateOf("") }
    var date by remember { mutableStateOf(LocalDate.now()) }
    var daily by remember { mutableStateOf(false) }
    var alarm by remember { mutableStateOf(true) }
    var pickingDate by remember { mutableStateOf(false) }
    var pickingTime by remember { mutableStateOf(false) }
    val time = rememberTimePickerState(LocalTime.now().plusHours(1).hour, 0, true)
    val millis = toMillis(date, time.hour, time.minute)
    val valid = title.isNotBlank() && (daily || millis > System.currentTimeMillis())

    AlertDialog(
        onDismissRequest = onDismiss,
        title = { Text("Yangi vazifa") },
        text = {
            Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                OutlinedTextField(title, { title = it }, label = { Text("Nomi") })
                OutlinedButton(onClick = { pickingTime = true }) { Text("Vaqt: %02d:%02d".format(time.hour, time.minute)) }
                if (!daily) OutlinedButton(onClick = { pickingDate = true }) { Text("Sana: ${shortDate(millis)}") }
                Row(verticalAlignment = Alignment.CenterVertically) { Checkbox(daily, { daily = it }); Text("Har kuni") }
                Row(verticalAlignment = Alignment.CenterVertically) { Checkbox(alarm, { alarm = it }); Text("Budilnik chalinsin") }
                if (title.isNotBlank() && !valid) Text("Vaqt o'tib ketgan", color = MaterialTheme.colorScheme.error)
            }
        },
        confirmButton = {
            TextButton(enabled = valid, onClick = { onSave(TaskEntity(title = title.trim(), timeMillis = millis, daily = daily, alarm = alarm)) }) { Text("Saqlash") }
        },
        dismissButton = { TextButton(onClick = onDismiss) { Text("Bekor") } }
    )
    if (pickingDate) PickDate(date, { pickingDate = false }) { date = it }
    if (pickingTime) AlertDialog(
        onDismissRequest = { pickingTime = false },
        confirmButton = { TextButton(onClick = { pickingTime = false }) { Text("Tayyor") } },
        text = { TimePicker(time) }
    )
}
