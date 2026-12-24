package uz.focusguard.service

import android.accessibilityservice.AccessibilityService
import android.content.Intent
import android.graphics.Rect
import android.os.Handler
import android.os.Looper
import android.os.PowerManager
import android.os.SystemClock
import android.view.accessibility.AccessibilityEvent
import android.view.accessibility.AccessibilityNodeInfo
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
    private var lastScan = 0L
    private val scannedApps = setOf(
        "org.telegram.messenger", "org.telegram.messenger.web", "org.telegram.plus", "org.thunderdog.challegram",
        "com.google.android.youtube", "com.instagram.android",
        "com.google.android.googlequicksearchbox", "ru.yandex.searchplugin", "com.yandex.searchapp",
        "com.yandex.browser.lite", "com.opera.gx", "com.duckduckgo.mobile.android", "com.heytap.browser",
        "com.vivo.browser", "com.transsion.phoenix"
    )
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
            Unlocked.clear()
            return
        }
        if (tick && now - lastStats > 30_000) {
            lastStats = now
            runCatching { limits.syncUsageStats() }
        }
        val root = rootInActiveWindow ?: return
        val pkg = root.packageName?.toString() ?: return
        if (pkg == packageName || pkg == "com.android.systemui" || isKeyboard(pkg)) return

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
                notice(now, pkg, "Taqiqlangan sayt", "Bu sayt yopildi.", back = true)
            }
            return
        }

        // Telegram kanali, YouTube yoki nomi noma'lum sayt: ekrandagi yozuvlar tekshiriladi.
        if ((barId != null || pkg in scannedApps) && now - lastScan > 1000) {
            lastScan = now
            if (adultOnScreen(root)) {
                notice(now, barId?.let { pkg }, "Taqiqlangan kontent", "Bu sahifa yopildi.", back = true)
                return
            }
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

        if (pkg in secure.lockedApps && !Unlocked.isOpen(pkg) && now - lastLaunch > 1000) {
            lastLaunch = now
            start(Intent(this, LockActivity::class.java).putExtra("pkg", pkg))
        }
    }

    /** Sarlavhada bitta yoki ekranda kamida uchta taqiqlangan so'z bo'lsa. */
    private fun adultOnScreen(root: AccessibilityNodeInfo): Boolean {
        val header = resources.displayMetrics.heightPixels * 0.16f
        val bounds = Rect()
        val queue = ArrayDeque<AccessibilityNodeInfo>()
        queue.add(root)
        var visited = 0
        var hits = 0
        while (queue.isNotEmpty() && visited++ < 1500) {
            val node = queue.removeFirst()
            val text = "${node.text ?: ""} ${node.contentDescription ?: ""}"
            val found = if (text.length > 1) Adult.count(text) else 0
            if (found > 0) {
                node.getBoundsInScreen(bounds)
                if (node.isVisibleToUser && bounds.bottom in 1..header.toInt() && !node.isEditable) return true
                if (node.isVisibleToUser) hits += found
                if (hits >= 3) return true
            }
            for (i in 0 until node.childCount) node.getChild(i)?.let { queue.add(it) }
        }
        return false
    }

    private fun notice(now: Long, browser: String?, title: String, message: String, back: Boolean = false) {
        if (now - lastLaunch <= 1500) return
        lastLaunch = now
        if (browser != null) lastUrl.remove(browser)
        // Avval orqaga: ilova qayta ochilganda o'sha sahifa turib qolmasin.
        if (back) performGlobalAction(GLOBAL_ACTION_BACK)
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

/** Ochilgan ilova ekran o'chguncha yoki undan 2 daqiqa uzoqlashilguncha qayta so'ralmaydi. */
object Unlocked {
    private const val GRACE = 2 * 60 * 1000L
    private val seen = HashMap<String, Long>()

    fun allow(pkg: String) { seen[pkg] = SystemClock.elapsedRealtime() }

    fun isOpen(pkg: String): Boolean {
        val last = seen[pkg] ?: return false
        if (SystemClock.elapsedRealtime() - last > GRACE) return false
        allow(pkg)
        return true
    }

    fun clear() = seen.clear()
}
