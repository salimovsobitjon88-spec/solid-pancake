package uz.focusguard

import android.content.Intent
import android.os.Bundle
import android.os.SystemClock
import android.view.WindowManager
import androidx.activity.compose.setContent
import androidx.compose.foundation.layout.*
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.fragment.app.FragmentActivity
import uz.focusguard.security.LockScreen
import uz.focusguard.ui.*

private const val DIARY = 4

class MainActivity : FragmentActivity() {
    private var unlocked by mutableStateOf(false)
    private var diaryUnlocked by mutableStateOf(false)
    private var tab by mutableIntStateOf(0)
    private var stoppedAt = 0L
    private var setup by mutableStateOf(false)

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        val app = application as FocusApp
        setup = !app.secure.onboarded
        route(intent)
        setContent {
            FocusTheme {
                if (!unlocked) {
                    LockScreen("Nazoratchi qulflangan") {
                        unlocked = true
                        // Bildirishnomadan kelinganda bitta tasdiq kundalikni ham ochadi.
                        if (tab == DIARY) diaryUnlocked = true
                    }
                } else if (setup) {
                    Surface(Modifier.fillMaxSize()) {
                        Box(Modifier.safeDrawingPadding()) { Onboarding { app.secure.onboarded = true; setup = false } }
                    }
                } else Main()
            }
        }
    }

    @Composable
    private fun Main() {
        val tabs = listOf(
            "Asosiy" to Icons.Default.Home, "Qulf" to Icons.Default.Lock, "Reja" to Icons.Default.Alarm,
            "Moliya" to Icons.Default.AccountBalanceWallet, "Daftar" to Icons.Default.Book
        )
        LaunchedEffect(tab) {
            if (tab == DIARY) window.addFlags(WindowManager.LayoutParams.FLAG_SECURE)
            else window.clearFlags(WindowManager.LayoutParams.FLAG_SECURE)
        }
        Scaffold(bottomBar = {
            NavigationBar {
                tabs.forEachIndexed { i, (name, icon) ->
                    NavigationBarItem(selected = tab == i, onClick = { tab = i }, icon = { Icon(icon, name) }, label = { Text(name) })
                }
            }
        }) { padding ->
            Box(Modifier.padding(padding).consumeWindowInsets(padding).imePadding()) {
                when (tab) {
                    0 -> Dashboard(onSettings = { setup = true })
                    1 -> AppLockScreen()
                    2 -> PlanScreen()
                    3 -> FinanceScreen()
                    else -> if (diaryUnlocked) DiaryScreen() else LockScreen("Kundalik qulflangan") { diaryUnlocked = true }
                }
            }
        }
    }

    private fun route(i: Intent) {
        if (i.getStringExtra("route") == "diary") {
            diaryUnlocked = false
            tab = DIARY
            setup = false
            i.removeExtra("route")
        }
    }

    override fun onNewIntent(intent: Intent) {
        super.onNewIntent(intent)
        setIntent(intent)
        route(intent)
    }

    override fun onStart() {
        super.onStart()
        (application as FocusApp).skipLockOnce = false
        // Bir daqiqadan qisqa chiqib kelinsa, PIN qayta so'ralmaydi.
        if (stoppedAt > 0 && SystemClock.elapsedRealtime() - stoppedAt > 60_000) unlocked = false
        stoppedAt = 0
    }

    override fun onStop() {
        super.onStop()
        if (!isChangingConfigurations && !(application as FocusApp).skipLockOnce) {
            stoppedAt = SystemClock.elapsedRealtime()
            diaryUnlocked = false
        }
    }
}
