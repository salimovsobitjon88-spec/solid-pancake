package uz.focusguard.ui

import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Delete
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.text.input.PasswordVisualTransformation
import androidx.compose.ui.unit.dp
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import uz.focusguard.FocusApp
import uz.focusguard.data.TaskEntity
import uz.focusguard.extra.*
import uz.focusguard.security.LockScreen
import uz.focusguard.vm.PlanViewModel
import androidx.lifecycle.viewmodel.compose.viewModel
import java.time.LocalDate

private val WEEK = listOf("Du", "Se", "Ch", "Pa", "Ju", "Sh", "Ya")

@Composable
private fun Page(content: @Composable ColumnScope.() -> Unit) {
    Column(Modifier.fillMaxSize().verticalScroll(rememberScrollState()), verticalArrangement = Arrangement.spacedBy(10.dp), content = content)
}

@Composable
private fun AppList(onDismiss: () -> Unit, row: @Composable (String, String) -> Unit) {
    val context = LocalContext.current
    var apps by remember { mutableStateOf<List<Pair<String, String>>>(emptyList()) }
    LaunchedEffect(Unit) { apps = withContext(Dispatchers.IO) { launcherApps(context) } }
    AlertDialog(
        onDismissRequest = onDismiss,
        confirmButton = { TextButton(onClick = onDismiss) { Text("Tayyor") } },
        text = { LazyColumn { items(apps, key = { it.first }) { row(it.first, it.second) } } }
    )
}

@Composable
fun FocusPage() {
    val context = LocalContext.current
    val store = remember { ExtraStore(context) }
    var left by remember { mutableLongStateOf(Focus.leftMs(context)) }
    var work by remember { mutableIntStateOf(25) }
    var choosing by remember { mutableStateOf(false) }
    var selected by remember { mutableStateOf(store.focusApps) }
    LaunchedEffect(Unit) { while (true) { left = Focus.leftMs(context); delay(500) } }
    Page {
        if (left > 0) {
            Text(if (Focus.isWork(context)) "Dars vaqti" else "Tanaffus", style = MaterialTheme.typography.titleLarge)
            Text(clockText(left), style = MaterialTheme.typography.displayLarge)
            OutlinedButton(onClick = { Focus.stop(context); left = 0 }) { Text("To'xtatish") }
        } else {
            Text("Ish vaqti: $work daqiqa")
            Slider(work.toFloat(), { work = it.toInt() }, valueRange = 5f..90f)
            Button(onClick = { Focus.start(context, work, true); left = Focus.leftMs(context) }) { Text("Darsni boshlash") }
            OutlinedButton(onClick = { Focus.start(context, 5, false); left = Focus.leftMs(context) }) { Text("5 daqiqa tanaffus") }
        }
        OutlinedButton(onClick = { choosing = true }) { Text("Dars paytida yopiladigan ilovalar") }
    }
    if (choosing) AppList({ choosing = false }) { pkg, label ->
        Row(verticalAlignment = Alignment.CenterVertically) {
            Checkbox(pkg in selected, { on -> selected = if (on) selected + pkg else selected - pkg; store.focusApps = selected })
            Text(label)
        }
    }
}

@Composable
fun StudyPage(plan: PlanViewModel = viewModel()) {
    val context = LocalContext.current
    val store = remember { ExtraStore(context) }
    var lessons by remember { mutableStateOf(store.lessons) }
    var subject by remember { mutableStateOf("") }
    var room by remember { mutableStateOf("") }
    var day by remember { mutableIntStateOf(1) }
    val time = rememberTimePickerState(8, 30, true)
    var picking by remember { mutableStateOf(false) }
    var work by remember { mutableStateOf("") }
    var due by remember { mutableStateOf(LocalDate.now().plusDays(7)) }
    var pickingDue by remember { mutableStateOf(false) }
    Page {
        Text("Dars jadvali", style = MaterialTheme.typography.titleLarge)
        lessons.sortedBy { it.day * 10000 + it.minute }.forEach { l ->
            Row(verticalAlignment = Alignment.CenterVertically) {
                Text("${WEEK[l.day - 1]} %02d:%02d  ${l.subject} ${l.room}".format(l.minute / 60, l.minute % 60), Modifier.weight(1f))
                IconButton(onClick = { Lessons.cancel(context, l.id); lessons = lessons - l; store.lessons = lessons }) {
                    Icon(Icons.Default.Delete, "O'chirish")
                }
            }
        }
        Row(horizontalArrangement = Arrangement.spacedBy(4.dp)) {
            WEEK.take(6).forEachIndexed { i, name -> FilterChip(day == i + 1, { day = i + 1 }, { Text(name) }) }
        }
        OutlinedTextField(subject, { subject = it }, label = { Text("Fan") }, modifier = Modifier.fillMaxWidth())
        OutlinedTextField(room, { room = it }, label = { Text("Xona") }, modifier = Modifier.fillMaxWidth())
        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            OutlinedButton(onClick = { picking = true }) { Text("Vaqt %02d:%02d".format(time.hour, time.minute)) }
            Button(enabled = subject.isNotBlank(), onClick = {
                val l = Lesson((lessons.maxOfOrNull { it.id } ?: 0) + 1, day, time.hour * 60 + time.minute, subject.trim(), room.trim())
                lessons = lessons + l; store.lessons = lessons; Lessons.schedule(context, l); subject = ""; room = ""
            }) { Text("Qo'shish") }
        }
        HorizontalDivider()
        Text("Uy vazifa va imtihon", style = MaterialTheme.typography.titleLarge)
        Text("Bir kun oldin 18:00 da eslatadi. Ro'yxati \"Reja\" bo'limida ko'rinadi.", style = MaterialTheme.typography.bodySmall)
        OutlinedTextField(work, { work = it }, label = { Text("Nima? (masalan: Matanaliz imtihoni)") }, modifier = Modifier.fillMaxWidth())
        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            OutlinedButton(onClick = { pickingDue = true }) { Text(shortDate(toMillis(due))) }
            Button(enabled = work.isNotBlank() && due.isAfter(LocalDate.now()), onClick = {
                plan.save(TaskEntity(title = "${work.trim()} — muddat ${shortDate(toMillis(due))}", timeMillis = toMillis(due.minusDays(1), 18, 0)))
                work = ""
            }) { Text("Qo'shish") }
        }
    }
    if (picking) AlertDialog(
        onDismissRequest = { picking = false },
        confirmButton = { TextButton(onClick = { picking = false }) { Text("Tayyor") } },
        text = { TimePicker(time) }
    )
    if (pickingDue) PickDate(due, { pickingDue = false }) { due = it }
}

@Composable
fun HabitsPage() {
    val context = LocalContext.current
    val store = remember { ExtraStore(context) }
    var habits by remember { mutableStateOf(store.habits) }
    var name by remember { mutableStateOf("") }
    val today = LocalDate.now().toEpochDay()
    fun update(v: List<Habit>) { habits = v; store.habits = v }
    Page {
        habits.forEach { h ->
            Row(verticalAlignment = Alignment.CenterVertically) {
                Checkbox(today in h.days, { on -> update(habits.map { if (it.id == h.id) it.copy(days = if (on) it.days + today else it.days - today) else it }) })
                Column(Modifier.weight(1f)) {
                    Text(h.name)
                    Text("Uzluksiz: ${h.streak()} kun", style = MaterialTheme.typography.bodySmall)
                }
                IconButton(onClick = { update(habits - h) }) { Icon(Icons.Default.Delete, "O'chirish") }
            }
        }
        OutlinedTextField(name, { name = it }, label = { Text("Yangi odat") }, modifier = Modifier.fillMaxWidth())
        Button(enabled = name.isNotBlank(), onClick = {
            update(habits + Habit((habits.maxOfOrNull { it.id } ?: 0) + 1, name.trim(), emptySet())); name = ""
        }) { Text("Qo'shish") }
    }
}

@Composable
fun ReportPage() {
    val context = LocalContext.current
    var week by remember { mutableStateOf<List<Pair<LocalDate, Long>>>(emptyList()) }
    var top by remember { mutableStateOf<List<Pair<String, Long>>>(emptyList()) }
    LaunchedEffect(Unit) {
        withContext(Dispatchers.IO) {
            val names = launcherApps(context).toMap()
            val days = (6 downTo 0).map { LocalDate.now().minusDays(it.toLong()) }.map { it to usageOn(context, it).filterKeys { k -> k in names } }
            val sum = HashMap<String, Long>()
            days.forEach { (_, m) -> m.forEach { (k, v) -> sum[k] = (sum[k] ?: 0) + v } }
            week = days.map { it.first to it.second.values.sum() }
            top = sum.entries.sortedByDescending { it.value }.take(10).map { names.getValue(it.key) to it.value }
        }
    }
    val color = MaterialTheme.colorScheme.primary
    Page {
        Text("So'nggi 7 kun", style = MaterialTheme.typography.titleLarge)
        val max = (week.maxOfOrNull { it.second } ?: 0).coerceAtLeast(1)
        Canvas(Modifier.fillMaxWidth().height(160.dp)) {
            val w = size.width / 7
            week.forEachIndexed { i, (_, ms) ->
                val h = size.height * ms / max
                drawRect(color, Offset(i * w + w * 0.15f, size.height - h), Size(w * 0.7f, h))
            }
        }
        Row(Modifier.fillMaxWidth()) {
            week.forEach { (d, ms) ->
                Column(Modifier.weight(1f), horizontalAlignment = Alignment.CenterHorizontally) {
                    Text(WEEK[d.dayOfWeek.value - 1])
                    Text("${ms / 60000}d", style = MaterialTheme.typography.bodySmall)
                }
            }
        }
        Text("Eng ko'p ishlatilgan ilovalar", style = MaterialTheme.typography.titleMedium)
        top.forEach { (label, ms) -> Text("$label — ${ms / 3600000} soat ${ms / 60000 % 60} daqiqa") }
    }
}

@Composable
fun LimitsPage() {
    val context = LocalContext.current
    val store = remember { ExtraStore(context) }
    val secure = (context.applicationContext as FocusApp).secure
    val scope = rememberCoroutineScope()
    var limits by remember { mutableStateOf(store.appLimits) }
    var minutes by remember { mutableIntStateOf(30) }
    var choosing by remember { mutableStateOf(false) }
    var reportOn by remember { mutableStateOf(store.reportOn) }
    var child by remember { mutableStateOf(store.childName) }
    var token by remember { mutableStateOf(secure.botToken) }
    var chat by remember { mutableStateOf(secure.chatId) }
    var status by remember { mutableStateOf("") }
    var names by remember { mutableStateOf(mapOf<String, String>()) }
    val time = rememberTimePickerState(store.reportMinute / 60, store.reportMinute % 60, true)
    var picking by remember { mutableStateOf(false) }
    LaunchedEffect(Unit) { names = withContext(Dispatchers.IO) { launcherApps(context).toMap() } }
    fun update(v: Map<String, Int>) { limits = v; store.appLimits = v }
    Page {
        Text("O'yin va ilovalarga kunlik limit", style = MaterialTheme.typography.titleLarge)
        Text("Yangi limit: $minutes daqiqa")
        Slider(minutes.toFloat(), { minutes = (it.toInt() / 5) * 5 }, valueRange = 5f..240f)
        OutlinedButton(onClick = { choosing = true }) { Text("Ilova qo'shish") }
        limits.forEach { (pkg, m) ->
            Row(verticalAlignment = Alignment.CenterVertically) {
                Text("${names[pkg] ?: pkg}: $m daqiqa", Modifier.weight(1f))
                IconButton(onClick = { update(limits - pkg) }) { Icon(Icons.Default.Delete, "O'chirish") }
            }
        }
        HorizontalDivider()
        Row(verticalAlignment = Alignment.CenterVertically) {
            Text("Otasiga Telegram orqali hisobot", Modifier.weight(1f), style = MaterialTheme.typography.titleMedium)
            Switch(reportOn, { reportOn = it; store.reportOn = it })
        }
        Text("1) @BotFather'da bot oching va tokenni shu yerga qo'ying. 2) Ota o'sha botga /start yozsin. 3) \"Chat ID ni topish\"ni bosing.", style = MaterialTheme.typography.bodySmall)
        OutlinedTextField(child, { child = it; store.childName = it }, label = { Text("Bolaning ismi") }, modifier = Modifier.fillMaxWidth())
        OutlinedTextField(token, { token = it.trim(); secure.botToken = token }, label = { Text("Bot tokeni") },
            visualTransformation = PasswordVisualTransformation(), singleLine = true, modifier = Modifier.fillMaxWidth())
        OutlinedTextField(chat, { chat = it.trim(); secure.chatId = chat }, label = { Text("Otaning chat ID si") },
            keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Number), singleLine = true, modifier = Modifier.fillMaxWidth())
        OutlinedButton(onClick = {
            scope.launch {
                val found = withContext(Dispatchers.IO) { Telegram.findChat(token) }
                if (found != null) { chat = found; secure.chatId = found; status = "Topildi" } else status = "Topilmadi. Avval botga /start yozing."
            }
        }) { Text("Chat ID ni topish") }
        OutlinedButton(onClick = { picking = true }) { Text("Har kuni %02d:%02d da yuborilsin".format(time.hour, time.minute)) }
        Button(onClick = {
            scope.launch {
                val ok = withContext(Dispatchers.IO) { Telegram.send(token, chat, Telegram.report(context)) }
                status = if (ok) "Yuborildi" else "Yuborilmadi. Internet, token va chat ID ni tekshiring."
            }
        }) { Text("Hozir sinab yuborish") }
        if (status.isNotEmpty()) Text(status)
    }
    if (choosing) AppList({ choosing = false }) { pkg, label ->
        Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
            Checkbox(pkg in limits, { on -> update(if (on) limits + (pkg to minutes) else limits - pkg) })
            Text(label)
        }
    }
    if (picking) AlertDialog(
        onDismissRequest = { picking = false },
        confirmButton = { TextButton(onClick = { store.reportMinute = time.hour * 60 + time.minute; picking = false }) { Text("Saqlash") } },
        text = { TimePicker(time) }
    )
}

@Composable
fun BackupPage() {
    val context = LocalContext.current
    val app = context.applicationContext as FocusApp
    val scope = rememberCoroutineScope()
    var unlocked by remember { mutableStateOf(false) }
    var status by remember { mutableStateOf("") }
    // Zaxirada kundalik ham bor, shuning uchun alohida tasdiq so'raladi.
    if (!unlocked) { LockScreen("Zaxira nusxa") { unlocked = true }; return }
    val save = rememberLauncherForActivityResult(ActivityResultContracts.CreateDocument("application/json")) { uri ->
        if (uri != null) scope.launch {
            status = if (runCatching { withContext(Dispatchers.IO) { Backup.export(app, uri) } }.isSuccess) "Saqlandi" else "Saqlanmadi"
        }
    }
    val open = rememberLauncherForActivityResult(ActivityResultContracts.OpenDocument()) { uri ->
        if (uri != null) scope.launch {
            status = if (runCatching { withContext(Dispatchers.IO) { Backup.restore(app, uri) } }.isSuccess) "Tiklandi" else "Fayl o'qilmadi"
        }
    }
    Page {
        Text("Reja, xarajat, kundalik, jadval, odat va limitlar bitta faylga saqlanadi. Fayl shifrlanmagan, uni boshqalarga bermang.")
        Button(onClick = { app.skipLockOnce = true; save.launch("nazoratchi-zaxira-${LocalDate.now()}.json") }) { Text("Zaxira saqlash") }
        OutlinedButton(onClick = { app.skipLockOnce = true; open.launch(arrayOf("*/*")) }) { Text("Zaxiradan tiklash") }
        if (status.isNotEmpty()) Text(status)
    }
}

@Composable
fun BudgetCard(spent: Long) {
    val context = LocalContext.current
    val store = remember { ExtraStore(context) }
    var budget by remember { mutableLongStateOf(store.budget) }
    var input by remember { mutableStateOf("") }
    LaunchedEffect(spent, budget) {
        val level = when { budget <= 0 -> 0; spent >= budget -> 2; spent >= budget * 8 / 10 -> 1; else -> 0 }
        val key = "${LocalDate.now().withDayOfMonth(1)}:$level"
        if (level > 0 && store.prefs.getString("budgetTold", "") != key) {
            Focus.notify(context, 4, "Oylik byudjet", if (level == 2) "Byudjet tugadi: ${money(spent)}" else "Byudjetning 80 foizi sarflandi")
            store.prefs.edit().putString("budgetTold", key).apply()
        }
    }
    Card(Modifier.fillMaxWidth()) {
        Column(Modifier.padding(12.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
            Text("Oylik byudjet", style = MaterialTheme.typography.titleMedium)
            if (budget > 0) {
                LinearProgressIndicator(progress = { (spent.toFloat() / budget).coerceIn(0f, 1f) }, modifier = Modifier.fillMaxWidth())
                Text("${money(spent)} / ${money(budget)}", color = if (spent >= budget) MaterialTheme.colorScheme.error else MaterialTheme.colorScheme.onSurface)
            }
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp), verticalAlignment = Alignment.CenterVertically) {
                OutlinedTextField(input, { v -> input = v.filter { it.isDigit() }.take(12) }, label = { Text("Summa") },
                    keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Number), singleLine = true, modifier = Modifier.weight(1f))
                Button(enabled = input.isNotEmpty(), onClick = { budget = input.toLong(); store.budget = budget; input = "" }) { Text("Saqlash") }
            }
        }
    }
}

@Composable
fun MoodRow(date: String) {
    val context = LocalContext.current
    val store = remember { ExtraStore(context) }
    var mood by remember(date) { mutableIntStateOf(store.mood(date)) }
    Row(horizontalArrangement = Arrangement.spacedBy(14.dp), verticalAlignment = Alignment.CenterVertically) {
        Text("Kayfiyat:")
        listOf("😞", "🙁", "😐", "🙂", "😄").forEachIndexed { i, face ->
            Text(face, style = if (mood == i + 1) MaterialTheme.typography.headlineMedium else MaterialTheme.typography.bodyMedium,
                modifier = Modifier.clickable { mood = i + 1; store.setMood(date, mood) })
        }
    }
}
