package uz.focusguard.service

import android.accessibilityservice.AccessibilityService
import android.content.Intent
import android.os.Handler
import android.os.Looper
import android.os.PowerManager
import android.os.SystemClock
import android.view.accessibility.AccessibilityEvent
import android.view.inputmethod.InputMethodManager
import uz.focusguard.FocusApp
import uz.focusguard.extra.ExtraStore
import uz.focusguard.extra.Focus
import uz.focusguard.extra.Study
import uz.focusguard.extra.Telegram
import uz.focusguard.extra.usageOn
import java.time.LocalDate
import kotlin.concurrent.thread
import uz.focusguard.limit.Adult
import uz.focusguard.limit.LimitStore
import uz.focusguard.limit.TrackedApp

class FocusAccessibilityService : AccessibilityService() {

    private val browsers = mapOf(
        "com.android.chrome" to "url_bar",
        "com.chrome.beta" to "url_bar",
        "com.brave.browser" to "url_bar",
        "com.microsoft.emmx" to "url_bar",
        "com.vivaldi.browser" to "url_bar",
        "com.kiwibrowser.browser" to "url_bar",
        "org.mozilla.firefox" to "mozac_browser_toolbar_url_view",
        "com.sec.android.app.sbrowser" to "location_bar_edit_text",
        "com.opera.browser" to "url_field",
        "com.opera.mini.native" to "url_field",
        "com.yandex.browser" to "bro_omnibar_address_title_text",
        "com.mi.globalbrowser" to "url",
        "com.UCMobile.intl" to "url"
    )

    private val handler = Handler(Looper.getMainLooper())
    private lateinit var limits: LimitStore
    private var lastTick = 0L
    private var lastStats = 0L
    private var lastLaunch = 0L
    private var lastReport = 0L
    private var lastUsage = 0L
    private var usagePkg = ""
    private var usedMs = 0L
    private val lastUrl = HashMap<String, String>()

    private val ticker = object : Runnable {
        override fun run() {
            check(tick = true)
            handler.postDelayed(this, 1000)
        }
    }

    override fun onServiceConnected() {
        limits = LimitStore(this)
        lastTick = SystemClock.elapsedRealtime()
        handler.removeCallbacks(ticker)
        handler.post(ticker)
    }

    override fun onAccessibilityEvent(event: AccessibilityEvent?) {
        if (::limits.isInitialized) check(tick = false)
    }

    override fun onInterrupt() {}

    override fun onDestroy() {
        handler.removeCallbacks(ticker)
        super.onDestroy()
    }

    private fun check(tick: Boolean) {
        val now = SystemClock.elapsedRealtime()
        val delta = (now - lastTick).coerceIn(0, 2000)
        if (tick) lastTick = now
        if (tick && now - lastReport > 60_000) {
            lastReport = now
            thread { runCatching { Telegram.tick(applicationContext) } }
        }
        if (!(getSystemService(POWER_SERVICE) as PowerManager).isInteractive) {
            Unlocked.packageName = null
            return
        }
        if (tick && now - lastStats > 30_000) {
            lastStats = now
            runCatching { limits.syncUsageStats() }
        }
        val root = rootInActiveWindow ?: return
        val pkg = root.packageName?.toString() ?: return
        if (pkg == packageName || pkg == "com.android.systemui" || isKeyboard(pkg)) return

        if (Unlocked.packageName != pkg) Unlocked.packageName = null
        val secure = (application as FocusApp).secure

        var target = TrackedApp.ofPackage(pkg)
        var browser: String? = null
        val barId = browsers[pkg]
        if (barId != null) {
            val bar = root.findAccessibilityNodeInfosByViewId("$pkg:id/$barId").firstOrNull()
            // Manzil satri yashirinib tursa, oxirgi ko'rilgan manzil saqlanadi.
            if (bar != null && !bar.isFocused) lastUrl[pkg] = bar.text?.toString().orEmpty()
            target = targetOfUrl(lastUrl[pkg].orEmpty())
            if (target != null) browser = pkg
        }

        // Kattalar sayti: avval orqaga qaytadi, keyin bosh ekranga chiqaradi. O'chirib bo'lmaydi.
        if (barId != null && Adult.matches(lastUrl[pkg].orEmpty())) {
            if (now - lastLaunch > 1500) {
                performGlobalAction(GLOBAL_ACTION_BACK)
                handler.postDelayed({ notice(SystemClock.elapsedRealtime(), pkg, "Taqiqlangan sayt", "Bu sayt yopildi.") }, 400)
            }
            return
        }

        val sleep = SleepStore(this)
        if (sleep.isNight() && (pkg in sleep.apps || target?.packages?.any { it in sleep.apps } == true)) {
            if (now - lastLaunch > 1500) {
                lastLaunch = now
                if (browser != null) lastUrl.remove(browser)
                performGlobalAction(GLOBAL_ACTION_HOME)
                start(Intent(this, SleepActivity::class.java))
            }
            return
        }

        val extra = ExtraStore(this)
        val studyUrl = barId != null && Study.isBlockedUrl(lastUrl[pkg].orEmpty())
        if ((pkg in Study.APPS || studyUrl) && Study.leftMs(this) > 0) {
            notice(now, if (studyUrl) pkg else null, "Dars vaqti", "Siz dars qilyapsiz. YouTube va Instagram ${Study.leftMs(this) / 60000 + 1} daqiqadan keyin ochiladi.")
            return
        }
        if (Focus.leftMs(this) > 0 && Focus.isWork(this) && (pkg in extra.focusApps || target?.packages?.any { it in extra.focusApps } == true)) {
            notice(now, browser, "Dars vaqti", "Fokus taymeri tugaguncha bu ilova yopiq.")
            return
        }
        val limit = extra.appLimits[pkg]
        if (limit != null) {
            if (now - lastUsage > 5000 || usagePkg != pkg) {
                lastUsage = now
                usagePkg = pkg
                usedMs = usageOn(this, LocalDate.now())[pkg] ?: 0
            }
            if (usedMs >= limit * 60_000L) {
                notice(now, null, "Vaqt tugadi", "Bugungi $limit daqiqalik limit tugadi. Ertaga yana mumkin.")
                return
            }
        }

        if (target != null) {
            val state = if (tick) limits.add(target, delta) else limits.state(target)
            if (state.blocked) {
                if (now - lastLaunch > 1500) {
                    lastLaunch = now
                    if (browser != null) lastUrl.remove(browser)
                    performGlobalAction(GLOBAL_ACTION_HOME)
                    start(Intent(this, BlockActivity::class.java).putExtra("target", target.name).putExtra("browser", browser))
                }
                return
            }
        }

        if (pkg in secure.lockedApps && Unlocked.packageName != pkg && now - lastLaunch > 1000) {
            lastLaunch = now
            start(Intent(this, LockActivity::class.java).putExtra("pkg", pkg))
        }
    }

    private fun notice(now: Long, browser: String?, title: String, message: String) {
        if (now - lastLaunch <= 1500) return
        lastLaunch = now
        if (browser != null) lastUrl.remove(browser)
        performGlobalAction(GLOBAL_ACTION_HOME)
        start(Intent(this, NoticeActivity::class.java).putExtra("title", title).putExtra("message", message))
    }

    private fun targetOfUrl(raw: String): TrackedApp? {
        val url = raw.trim().lowercase().removePrefix("https://").removePrefix("http://").removePrefix("www.")
        if (url.isEmpty() || url.contains(' ')) return null
        val host = url.substringBefore('/').substringBefore('?')
        val path = url.removePrefix(host)
        return when {
            host == "tiktok.com" || host.endsWith(".tiktok.com") -> TrackedApp.TIKTOK
            host == "m.instagram.com" -> TrackedApp.INSTAGRAM
            host == "instagram.com" && path.startsWith("/reel") -> TrackedApp.INSTAGRAM
            else -> null
        }
    }

    private fun isKeyboard(pkg: String) =
        (getSystemService(INPUT_METHOD_SERVICE) as InputMethodManager).enabledInputMethodList.any { it.packageName == pkg }

    private fun start(i: Intent) = startActivity(i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_CLEAR_TOP))
}

/** Barmoq izi bilan ochilgan ilova: boshqa ilovaga o'tilguncha qayta so'ralmaydi. */
object Unlocked {
    var packageName: String? = null
}
