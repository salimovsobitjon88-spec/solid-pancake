@file:OptIn(ExperimentalMaterial3Api::class)

package uz.focusguard.ui

import android.os.Build
import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.graphics.Color
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import uz.focusguard.data.ThemeStore
import java.text.NumberFormat
import java.time.*
import java.time.format.DateTimeFormatter
import java.util.Locale

@Composable
fun FocusTheme(content: @Composable () -> Unit) {
    val context = LocalContext.current
    val flow = remember { ThemeStore.mode(context) }
    val mode by flow.collectAsStateWithLifecycle(0)
    val dark = when (mode) { 1 -> false; 2 -> true; else -> isSystemInDarkTheme() }
    val colors = if (Build.VERSION.SDK_INT >= 31) {
        if (dark) dynamicDarkColorScheme(context) else dynamicLightColorScheme(context)
    } else if (dark) darkColorScheme(primary = Color(0xFF9FA8FF)) else lightColorScheme(primary = Color(0xFF3F51B5))
    MaterialTheme(colorScheme = colors, content = content)
}

private val zone get() = ZoneId.systemDefault()
fun dayOf(millis: Long): LocalDate = Instant.ofEpochMilli(millis).atZone(zone).toLocalDate()
fun shortDate(millis: Long): String = dayOf(millis).format(DateTimeFormatter.ofPattern("dd.MM.yyyy"))
fun dateTime(millis: Long): String = Instant.ofEpochMilli(millis).atZone(zone).format(DateTimeFormatter.ofPattern("dd.MM HH:mm"))
fun toMillis(date: LocalDate, hour: Int = 12, minute: Int = 0) = date.atTime(hour, minute).atZone(zone).toInstant().toEpochMilli()
fun money(v: Long): String = NumberFormat.getIntegerInstance(Locale.FRANCE).format(v) + " so'm"
fun clockText(ms: Long): String {
    val s = ms / 1000
    return String.format(Locale.US, "%02d:%02d:%02d", s / 3600, s / 60 % 60, s % 60)
}

/** DatePicker sanani UTC yarim tunida qaytaradi. */
@Composable
fun PickDate(initial: LocalDate, onDismiss: () -> Unit, onPick: (LocalDate) -> Unit) {
    val state = rememberDatePickerState(initialSelectedDateMillis = initial.atStartOfDay(ZoneOffset.UTC).toInstant().toEpochMilli())
    DatePickerDialog(
        onDismissRequest = onDismiss,
        confirmButton = {
            TextButton(onClick = {
                state.selectedDateMillis?.let { onPick(Instant.ofEpochMilli(it).atZone(ZoneOffset.UTC).toLocalDate()) }
                onDismiss()
            }) { Text("Tanlash") }
        },
        dismissButton = { TextButton(onClick = onDismiss) { Text("Bekor") } }
    ) { DatePicker(state) }
}
