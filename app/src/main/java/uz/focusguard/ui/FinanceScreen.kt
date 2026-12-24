package uz.focusguard.ui

import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Delete
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.unit.dp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.lifecycle.viewmodel.compose.viewModel
import uz.focusguard.FocusApp
import uz.focusguard.data.TxEntity
import uz.focusguard.vm.FinanceViewModel
import java.time.DayOfWeek
import java.time.LocalDate
import java.time.temporal.TemporalAdjusters

@Composable
private fun Totals(name: String, list: List<TxEntity>) {
    val income = list.filter { it.income }.sumOf { it.amount }
    val expense = list.filter { !it.income }.sumOf { it.amount }
    Card(Modifier.fillMaxWidth()) {
        Column(Modifier.padding(12.dp)) {
            Text("$name: ${money(income - expense)}", style = MaterialTheme.typography.titleMedium)
            Text("Kirim ${money(income)} • Chiqim ${money(expense)}", style = MaterialTheme.typography.bodySmall)
        }
    }
}

@Composable
fun FinanceScreen(vm: FinanceViewModel = viewModel()) {
    val items by vm.items.collectAsStateWithLifecycle()
    val app = LocalContext.current.applicationContext as FocusApp
    val csv = rememberLauncherForActivityResult(ActivityResultContracts.CreateDocument("text/csv")) { uri ->
        if (uri != null) vm.exportCsv(uri)
    }
    var income by remember { mutableStateOf(false) }
    var amount by remember { mutableStateOf("") }
    var category by remember { mutableStateOf("Oziq-ovqat") }
    var note by remember { mutableStateOf("") }
    var date by remember { mutableStateOf(LocalDate.now()) }
    var picking by remember { mutableStateOf(false) }
    val categories = if (income) listOf("Oylik", "Stipendiya", "Sovg'a", "Boshqa")
    else listOf("Oziq-ovqat", "Transport", "O'qish", "Kiyim", "Aloqa", "Boshqa")

    val now = LocalDate.now()
    val weekStart = now.with(TemporalAdjusters.previousOrSame(DayOfWeek.MONDAY))

    LazyColumn(
        Modifier.fillMaxSize().padding(horizontal = 16.dp),
        verticalArrangement = Arrangement.spacedBy(8.dp),
        contentPadding = PaddingValues(vertical = 8.dp)
    ) {
        item { Text("Xarajatlar", style = MaterialTheme.typography.headlineSmall) }
        item { BudgetCard(items.filter { !it.income && dayOf(it.dateMillis).let { d -> d.year == now.year && d.month == now.month } }.sumOf { it.amount }) }
        item { Totals("Bugun", items.filter { dayOf(it.dateMillis) == now }) }
        item { Totals("Hafta", items.filter { dayOf(it.dateMillis) in weekStart..weekStart.plusDays(6) }) }
        item { Totals("Oy", items.filter { dayOf(it.dateMillis).let { d -> d.year == now.year && d.month == now.month } }) }
        item {
            Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    FilterChip(!income, { income = false; category = "Oziq-ovqat" }, { Text("Chiqim") })
                    FilterChip(income, { income = true; category = "Oylik" }, { Text("Kirim") })
                }
                OutlinedTextField(
                    amount, { v -> amount = v.filter { it.isDigit() }.take(12) }, label = { Text("Summa (so'm)") },
                    keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Number), singleLine = true, modifier = Modifier.fillMaxWidth()
                )
                Row(Modifier.horizontalScroll(rememberScrollState()), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    categories.forEach { c -> FilterChip(category == c, { category = c }, { Text(c) }) }
                }
                OutlinedTextField(note, { note = it }, label = { Text("Izoh") }, modifier = Modifier.fillMaxWidth())
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    OutlinedButton(onClick = { picking = true }) { Text(shortDate(toMillis(date))) }
                    Button(enabled = (amount.toLongOrNull() ?: 0) > 0, onClick = {
                        vm.add(TxEntity(income = income, amount = amount.toLong(), category = category, note = note.trim(), dateMillis = toMillis(date)))
                        amount = ""; note = ""
                    }) { Text("Qo'shish") }
                }
                OutlinedButton(onClick = { app.skipLockOnce = true; csv.launch("xarajatlar-$now.csv") }, Modifier.fillMaxWidth()) {
                    Text("CSV eksport")
                }
            }
        }
        items(items, key = { it.id }) { t ->
            Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
                Column(Modifier.weight(1f)) {
                    Text("${t.category}  ${t.note}")
                    Text(shortDate(t.dateMillis), style = MaterialTheme.typography.bodySmall)
                }
                Text(
                    (if (t.income) "+" else "−") + money(t.amount),
                    color = if (t.income) Color(0xFF2E9E57) else MaterialTheme.colorScheme.error
                )
                IconButton(onClick = { vm.delete(t) }) { Icon(Icons.Default.Delete, "O'chirish") }
            }
        }
    }
    if (picking) PickDate(date, { picking = false }) { date = it }
}
