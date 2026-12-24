package uz.focusguard.service

import android.content.Context
import android.content.Intent
import android.media.MediaPlayer
import android.os.Bundle
import android.speech.tts.TextToSpeech
import androidx.activity.OnBackPressedCallback
import androidx.activity.compose.setContent
import androidx.compose.foundation.layout.*
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Bedtime
import androidx.compose.material3.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.fragment.app.FragmentActivity
import uz.focusguard.limit.TrackedApp
import uz.focusguard.ui.FocusTheme
import java.io.File
import java.time.LocalTime
import java.util.Locale

const val DEFAULT_SLEEP_TEXT = "Siz hozir uxlashingiz kerak. Bu ilovani ocholmaysiz. Ertaga ishga borishingiz kerak. " +
    "Telefon nuri asablaringizga ta'sir qiladi va charchoqni ko'paytiradi. " +
    "Uyqungiz kelmayotgan bo'lsa, qog'oz kitob o'qing."

class SleepStore(context: Context) {
    private val p = context.getSharedPreferences("sleep", Context.MODE_PRIVATE)
    val audio = File(context.filesDir, "sleep_audio")

    var enabled: Boolean
        get() = p.getBoolean("on", false)
        set(v) { p.edit().putBoolean("on", v).apply() }
    var start: Int
        get() = p.getInt("start", 23 * 60)
        set(v) { p.edit().putInt("start", v).apply() }
    var end: Int
        get() = p.getInt("end", 5 * 60 + 30)
        set(v) { p.edit().putInt("end", v).apply() }
    var text: String
        get() = p.getString("text", DEFAULT_SLEEP_TEXT)!!
        set(v) { p.edit().putString("text", v).apply() }
    var apps: Set<String>
        get() = p.getStringSet("apps", TrackedApp.entries.flatMap { it.packages }.toSet())!!.toSet()
        set(v) { p.edit().putStringSet("apps", v).apply() }

    fun isNight(): Boolean {
        if (!enabled) return false
        val now = LocalTime.now().let { it.hour * 60 + it.minute }
        return if (start <= end) now >= start && now < end else now >= start || now < end
    }
}

/** Foydalanuvchi tanlagan audio; bo'lmasa telefonning nutq sintezi. */
class SleepVoice(private val context: Context) {
    private var player: MediaPlayer? = null
    private var tts: TextToSpeech? = null

    fun play() {
        stop()
        val store = SleepStore(context)
        if (store.audio.exists()) {
            val ok = runCatching {
                player = MediaPlayer().apply {
                    setDataSource(store.audio.absolutePath)
                    prepare()
                    start()
                }
            }.isSuccess
            if (ok) return
        }
        var engine: TextToSpeech? = null
        engine = TextToSpeech(context.applicationContext) { status ->
            val t = engine
            if (status == TextToSpeech.SUCCESS && t != null && t === tts) {
                // O'zbek ovozi bo'lmasa, turkcha ovoz lotin matnini yaqinroq o'qiydi.
                val locale = listOf(Locale("uz", "UZ"), Locale("tr", "TR"))
                    .firstOrNull { t.isLanguageAvailable(it) >= TextToSpeech.LANG_AVAILABLE }
                if (locale != null) t.language = locale
                t.speak(store.text, TextToSpeech.QUEUE_FLUSH, null, "sleep")
            }
        }
        tts = engine
    }

    fun stop() {
        player?.release()
        player = null
        tts?.shutdown()
        tts = null
    }
}

class SleepActivity : FragmentActivity() {
    private val voice by lazy { SleepVoice(this) }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        onBackPressedDispatcher.addCallback(this, object : OnBackPressedCallback(true) {
            override fun handleOnBackPressed() = home()
        })
        val message = SleepStore(this).text
        setContent {
            FocusTheme {
                Surface(Modifier.fillMaxSize()) {
                    Column(
                        Modifier.fillMaxSize().safeDrawingPadding().padding(32.dp),
                        horizontalAlignment = Alignment.CenterHorizontally,
                        verticalArrangement = Arrangement.Center
                    ) {
                        Icon(Icons.Default.Bedtime, null, Modifier.size(96.dp), tint = MaterialTheme.colorScheme.primary)
                        Spacer(Modifier.height(24.dp))
                        Text("Uyqu vaqti", style = MaterialTheme.typography.headlineMedium)
                        Spacer(Modifier.height(16.dp))
                        Text(message, textAlign = TextAlign.Center)
                        Spacer(Modifier.height(32.dp))
                        Button(onClick = { home() }) { Text("Yopish") }
                    }
                }
            }
        }
        voice.play()
    }

    override fun onNewIntent(intent: Intent) {
        super.onNewIntent(intent)
        voice.play()
    }

    override fun onStop() {
        super.onStop()
        voice.stop()
    }

    private fun home() {
        startActivity(Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_HOME).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
        finish()
    }
}
