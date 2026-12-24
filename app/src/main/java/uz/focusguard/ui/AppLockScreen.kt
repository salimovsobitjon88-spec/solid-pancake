package uz.focusguard.ui

import android.content.Intent
import androidx.compose.foundation.Image
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.ImageBitmap
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import androidx.core.graphics.drawable.toBitmap
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import uz.focusguard.FocusApp

private data class AppInfo(val pkg: String, val label: String, val icon: ImageBitmap)

@Composable
fun AppLockScreen() {
    val context = LocalContext.current
    val store = (context.applicationContext as FocusApp).secure
    var locked by remember { mutableStateOf(store.lockedApps) }
    var query by remember { mutableStateOf("") }
    var apps by remember { mutableStateOf<List<AppInfo>?>(null) }

    LaunchedEffect(Unit) {
        apps = withContext(Dispatchers.IO) {
            val pm = context.packageManager
            pm.queryIntentActivities(Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_LAUNCHER), 0)
                .map { it.activityInfo }
                .distinctBy { it.packageName }
                .filter { it.packageName != context.packageName }
                .map { AppInfo(it.packageName, it.loadLabel(pm).toString(), it.loadIcon(pm).toBitmap(96, 96).asImageBitmap()) }
                .sortedBy { it.label.lowercase() }
        }
    }

    Column(Modifier.fillMaxSize().padding(horizontal = 16.dp)) {
        Text("Ilovalarni qulflash", style = MaterialTheme.typography.headlineSmall, modifier = Modifier.padding(vertical = 8.dp))
        OutlinedTextField(query, { query = it }, label = { Text("Qidirish") }, singleLine = true, modifier = Modifier.fillMaxWidth())
        val list = apps
        if (list == null) LinearProgressIndicator(Modifier.fillMaxWidth().padding(top = 16.dp))
        else LazyColumn(Modifier.fillMaxSize()) {
            items(list.filter { it.label.contains(query, ignoreCase = true) }, key = { it.pkg }) { app ->
                Row(Modifier.fillMaxWidth().padding(vertical = 6.dp), verticalAlignment = Alignment.CenterVertically) {
                    Image(app.icon, null, Modifier.size(40.dp))
                    Text(app.label, Modifier.weight(1f).padding(horizontal = 12.dp))
                    Switch(checked = app.pkg in locked, onCheckedChange = { on ->
                        locked = if (on) locked + app.pkg else locked - app.pkg
                        store.lockedApps = locked
                    })
                }
            }
        }
    }
}
