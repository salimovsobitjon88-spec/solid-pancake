package uz.focusguard.ui

import androidx.activity.compose.BackHandler
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.lifecycle.viewmodel.compose.viewModel
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch
import uz.focusguard.data.TaskEntity
import uz.focusguard.data.ThemeStore
import uz.focusguard.limit.*
import uz.focusguard.vm.FinanceViewModel
import uz.focusguard.vm.PlanViewModel
import java.time.*

fun nextRun(t: TaskEntity): Long? {
    val now = System.currentTimeMillis()
    if (!t.daily) return t.timeMillis.takeIf { it > now && t.doneDay == null }
    val time = Instant.ofEpochMilli(t.timeMillis).atZone(ZoneId.systemDefault()).toLocalTime()
    val today = toMillis(LocalDate.now(), time.hour, time.minute)
    return if (today > now) today else toMillis(LocalDate.now().plusDays(1), time.hour, time.minute)
}

@Composable
fun LimitCards() {
    val context = LocalContext.current
    val store = remember { LimitStore(context) }
    var states by remember { mutableStateOf(TrackedApp.entries.map { it to store.state(it) }) }
    LaunchedEffect(Unit) {
        while (true) {
            runCatching { store.syncUsageStats() }
            states = TrackedApp.entries.map { it to store.state(it) }
            delay(5000)
        }
    }
    states.forEach { (target, s) ->
        Card(Modifier.fillMaxWidth()) {
            Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                Text(target.label, style = MaterialTheme.typography.titleMedium)
                LinearProgressIndicator(
                    progress = { s.leftMs.toFloat() / LIMIT_MS },
                    modifier = Modifier.fillMaxWidth().height(10.dp)
                )
                Text(
                    if (s.blocked) "Bloklangan: ${clockText(s.blockedMs)} (${dateTime(s.blockedUntil)} gacha)"
                    else "Qolgan vaqt: ${clockText(s.leftMs)}",
                    color = if (s.blocked) MaterialTheme.colorScheme.error else MaterialTheme.colorScheme.onSurface
                )
            }
        }
    }
}

@Composable
fun Dashboard(onSettings: () -> Unit, plan: PlanViewModel = viewModel(), finance: FinanceViewModel = viewModel()) {
    val context = LocalContext.current
    val scope = rememberCoroutineScope()
    val tasks by plan.tasks.collectAsStateWithLifecycle()
    val items by finance.items.collectAsStateWithLifecycle()
    val mode by remember { ThemeStore.mode(context) }.collectAsStateWithLifecycle(0)
    val next = tasks.mapNotNull { t -> nextRun(t)?.let { t to it } }.minByOrNull { it.second }
    val today = items.filter { dayOf(it.dateMillis) == LocalDate.now() }
    val income = today.filter { it.income }.sumOf { it.amount }
    val expense = today.filter { !it.income }.sumOf { it.amount }

    var page by remember { mutableStateOf<String?>(null) }
    val pages = listOf("Fokus taymeri", "Dars jadvali", "Odatlar", "Ekran vaqti", "O'yin limiti va ota nazorati", "Zaxira nusxa")
    page?.let { current ->
        BackHandler { page = null }
        Column(Modifier.fillMaxSize().padding(16.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
            TextButton(onClick = { page = null }) { Text("← $current") }
            when (current) {
                pages[0] -> FocusPage()
                pages[1] -> StudyPage()
                pages[2] -> HabitsPage()
                pages[3] -> ReportPage()
                pages[4] -> LimitsPage()
                else -> BackupPage()
            }
        }
        return
    }

    Column(
        Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(16.dp),
        verticalArrangement = Arrangement.spacedBy(12.dp)
    ) {
        Text("Nazoratchi", style = MaterialTheme.typography.headlineMedium)
        StudyButton()
        LimitCards()
        pages.forEach { name -> FilledTonalButton(onClick = { page = name }, Modifier.fillMaxWidth()) { Text(name) } }
        SleepCard()
        Card(Modifier.fillMaxWidth()) {
            Column(Modifier.padding(16.dp)) {
                Text("Keyingi reja", style = MaterialTheme.typography.titleMedium)
                Text(next?.let { "${dateTime(it.second)} — ${it.first.title}" } ?: "Reja yo'q")
            }
        }
        Card(Modifier.fillMaxWidth()) {
            Column(Modifier.padding(16.dp)) {
                Text("Bugungi balans", style = MaterialTheme.typography.titleMedium)
                Text(money(income - expense), style = MaterialTheme.typography.headlineSmall)
                Text("Kirim: ${money(income)}   Chiqim: ${money(expense)}")
            }
        }
        Text("Ko'rinish")
        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            listOf("Tizim", "Yorug'", "Qorong'u").forEachIndexed { i, name ->
                FilterChip(selected = mode == i, onClick = { scope.launch { ThemeStore.set(context, i) } }, label = { Text(name) })
            }
        }
        OutlinedButton(onClick = onSettings, Modifier.fillMaxWidth()) { Text("Ruxsatlar va sozlamalar") }
    }
}
