package uz.focusguard.service

import android.content.Intent
import android.net.Uri
import android.os.Bundle
import androidx.activity.OnBackPressedCallback
import androidx.activity.compose.setContent
import androidx.compose.foundation.layout.*
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Block
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.fragment.app.FragmentActivity
import kotlinx.coroutines.delay
import uz.focusguard.limit.LimitStore
import uz.focusguard.limit.TrackedApp
import uz.focusguard.security.LockScreen
import uz.focusguard.ui.FocusTheme
import uz.focusguard.ui.clockText
import uz.focusguard.ui.dateTime

private fun FragmentActivity.goHome() {
    startActivity(Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_HOME).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
    finish()
}

private fun FragmentActivity.backGoesHome() {
    onBackPressedDispatcher.addCallback(this, object : OnBackPressedCallback(true) {
        override fun handleOnBackPressed() = goHome()
    })
}

class LockActivity : FragmentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        backGoesHome()
        show()
    }

    override fun onNewIntent(intent: Intent) {
        super.onNewIntent(intent)
        setIntent(intent)
        show()
    }

    private fun show() {
        val pkg = intent.getStringExtra("pkg") ?: return finish()
        val label = runCatching { packageManager.getApplicationLabel(packageManager.getApplicationInfo(pkg, 0)).toString() }.getOrDefault(pkg)
        setContent {
            FocusTheme {
                key(pkg) { LockScreen("$label qulflangan") { Unlocked.packageName = pkg; finish() } }
            }
        }
    }
}

class BlockActivity : FragmentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        backGoesHome()
        show()
    }

    override fun onNewIntent(intent: Intent) {
        super.onNewIntent(intent)
        setIntent(intent)
        show()
    }

    private fun show() {
        val target = TrackedApp.valueOf(intent.getStringExtra("target") ?: return finish())
        val browser = intent.getStringExtra("browser")
        val store = LimitStore(this)
        setContent {
            FocusTheme {
                var state by remember { mutableStateOf(store.state(target)) }
                LaunchedEffect(Unit) { while (true) { delay(1000); state = store.state(target) } }
                Surface(Modifier.fillMaxSize()) {
                    Column(
                        Modifier.fillMaxSize().safeDrawingPadding().padding(32.dp),
                        horizontalAlignment = Alignment.CenterHorizontally,
                        verticalArrangement = Arrangement.Center
                    ) {
                        Icon(Icons.Default.Block, null, Modifier.size(96.dp), tint = MaterialTheme.colorScheme.error)
                        Spacer(Modifier.height(24.dp))
                        Text("${target.label} bloklangan", style = MaterialTheme.typography.headlineMedium)
                        Text("Kunlik 2 soatlik limit tugadi.", textAlign = TextAlign.Center)
                        Spacer(Modifier.height(16.dp))
                        if (state.blocked) {
                            Text(clockText(state.blockedMs), style = MaterialTheme.typography.displaySmall)
                            Text("Ochiladi: ${dateTime(state.blockedUntil)}")
                        } else Text("Blok tugadi.")
                        Spacer(Modifier.height(32.dp))
                        Button(onClick = {
                            if (browser != null) {
                                runCatching {
                                    startActivity(Intent(Intent.ACTION_VIEW, Uri.parse("https://www.google.com")).setPackage(browser).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
                                }
                                finish()
                            } else goHome()
                        }) { Text(if (browser != null) "Boshqa sahifaga o'tish" else "Bosh ekran") }
                    }
                }
            }
        }
    }
}

class NoticeActivity : FragmentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        backGoesHome()
        show()
    }

    override fun onNewIntent(intent: Intent) {
        super.onNewIntent(intent)
        setIntent(intent)
        show()
    }

    private fun show() {
        val title = intent.getStringExtra("title").orEmpty()
        val message = intent.getStringExtra("message").orEmpty()
        setContent {
            FocusTheme {
                Surface(Modifier.fillMaxSize()) {
                    Column(
                        Modifier.fillMaxSize().safeDrawingPadding().padding(32.dp),
                        horizontalAlignment = Alignment.CenterHorizontally,
                        verticalArrangement = Arrangement.Center
                    ) {
                        Icon(Icons.Default.Block, null, Modifier.size(96.dp), tint = MaterialTheme.colorScheme.error)
                        Spacer(Modifier.height(24.dp))
                        Text(title, style = MaterialTheme.typography.headlineMedium)
                        Text(message, textAlign = TextAlign.Center)
                        Spacer(Modifier.height(32.dp))
                        Button(onClick = { goHome() }) { Text("Bosh ekran") }
                    }
                }
            }
        }
    }
}
