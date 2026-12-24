package uz.focusguard.ui

import android.Manifest
import android.app.AlarmManager
import android.app.AppOpsManager
import android.app.NotificationManager
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.net.Uri
import android.os.Build
import android.os.Process
import android.provider.Settings
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.text.input.PasswordVisualTransformation
import androidx.compose.ui.unit.dp
import androidx.fragment.app.FragmentActivity
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LifecycleEventEffect
import uz.focusguard.FocusApp
import uz.focusguard.security.hasBiometric
import uz.focusguard.service.FocusAccessibilityService

private fun usageAllowed(c: Context): Boolean {
    val ops = c.getSystemService(AppOpsManager::class.java)
    return ops.unsafeCheckOpNoThrow(AppOpsManager.OPSTR_GET_USAGE_STATS, Process.myUid(), c.packageName) == AppOpsManager.MODE_ALLOWED
}

private fun accessibilityOn(c: Context): Boolean {
    val enabled = Settings.Secure.getString(c.contentResolver, Settings.Secure.ENABLED_ACCESSIBILITY_SERVICES).orEmpty()
    return enabled.contains("${c.packageName}/${FocusAccessibilityService::class.java.name}")
}

@Composable
private fun Item(title: String, hint: String, ok: Boolean, onClick: () -> Unit) {
    Card(Modifier.fillMaxWidth()) {
        Row(Modifier.padding(12.dp), verticalAlignment = Alignment.CenterVertically) {
            Column(Modifier.weight(1f)) {
                Text((if (ok) "✅ " else "⚠️ ") + title, style = MaterialTheme.typography.titleMedium)
                Text(hint, style = MaterialTheme.typography.bodySmall)
            }
            if (!ok) TextButton(onClick = onClick) { Text("Yoqish") }
        }
    }
}

@Composable
fun Onboarding(onDone: () -> Unit) {
    val context = LocalContext.current
    val app = context.applicationContext as FocusApp
    var refresh by remember { mutableIntStateOf(0) }
    LifecycleEventEffect(Lifecycle.Event.ON_RESUME) { refresh++ }
    val notify = rememberLauncherForActivityResult(ActivityResultContracts.RequestPermission()) { refresh++ }
    var newPin by remember { mutableStateOf("") }
    var saved by remember { mutableStateOf(false) }

    fun go(action: String, own: Boolean = false) {
        app.skipLockOnce = true
        val i = Intent(action)
        if (own) i.data = Uri.parse("package:${context.packageName}")
        runCatching { context.startActivity(i) }.onFailure { context.startActivity(Intent(Settings.ACTION_SETTINGS)) }
    }

    key(refresh) {
        val nm = context.getSystemService(NotificationManager::class.java)
        Column(
            Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(16.dp),
            verticalArrangement = Arrangement.spacedBy(10.dp)
        ) {
            Text("Ruxsatlarni yoqing", style = MaterialTheme.typography.headlineSmall)
            Text("Maxsus imkoniyatlar tugmasi kulrang bo'lsa: Ilova ma'lumoti → yuqoridagi ⋮ → \"Cheklangan sozlamalarga ruxsat berish\".")
            OutlinedButton(onClick = { go(Settings.ACTION_APPLICATION_DETAILS_SETTINGS, true) }) { Text("Ilova ma'lumoti") }
            Item("Foydalanish statistikasi", "Instagram/TikTok vaqtini hisoblash", usageAllowed(context)) { go(Settings.ACTION_USAGE_ACCESS_SETTINGS) }
            Item("Maxsus imkoniyatlar", "Qulflash va bloklash uchun shart", accessibilityOn(context)) { go(Settings.ACTION_ACCESSIBILITY_SETTINGS) }
            Item("Boshqa ilovalar ustida ko'rsatish", "Blok oynasi uchun", Settings.canDrawOverlays(context)) { go(Settings.ACTION_MANAGE_OVERLAY_PERMISSION, true) }
            Item("Bildirishnomalar", "Budilnik va 22:00 eslatmasi", nm.areNotificationsEnabled()) {
                if (Build.VERSION.SDK_INT >= 33 && context.checkSelfPermission(Manifest.permission.POST_NOTIFICATIONS) != PackageManager.PERMISSION_GRANTED) {
                    app.skipLockOnce = true
                    notify.launch(Manifest.permission.POST_NOTIFICATIONS)
                } else {
                    app.skipLockOnce = true
                    context.startActivity(Intent(Settings.ACTION_APP_NOTIFICATION_SETTINGS).putExtra(Settings.EXTRA_APP_PACKAGE, context.packageName))
                }
            }
            if (Build.VERSION.SDK_INT >= 31) {
                Item("Aniq budilnik", "Budilnik o'z vaqtida chalinishi uchun", context.getSystemService(AlarmManager::class.java).canScheduleExactAlarms()) {
                    go(Settings.ACTION_REQUEST_SCHEDULE_EXACT_ALARM, true)
                }
            }
            if (Build.VERSION.SDK_INT >= 34) {
                Item("To'liq ekranli budilnik", "Ekran o'chiq paytda oyna chiqishi", nm.canUseFullScreenIntent()) {
                    go(Settings.ACTION_MANAGE_APP_USE_FULL_SCREEN_INTENT, true)
                }
            }
            Item("Barmoq izi", "Telefon sozlamalarida barmoq izi qo'shing", hasBiometric(context as FragmentActivity)) { go(Settings.ACTION_SECURITY_SETTINGS) }
            Text("Batareya sozlamasida Nazoratchi uchun \"Cheklanmagan\" rejimini tanlang, aks holda telefon xizmatni o'chirib qo'yishi mumkin.")

            OutlinedTextField(
                newPin, { v -> newPin = v.filter { it.isDigit() }.take(8); saved = false }, label = { Text("Yangi PIN (ixtiyoriy)") },
                visualTransformation = PasswordVisualTransformation(),
                keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.NumberPassword), singleLine = true
            )
            OutlinedButton(enabled = newPin.length >= 4, onClick = { app.secure.setPin(newPin); newPin = ""; saved = true }) {
                Text(if (saved) "PIN saqlandi" else "PINni almashtirish")
            }
            Button(onClick = onDone, Modifier.fillMaxWidth()) { Text("Davom etish") }
        }
    }
}
