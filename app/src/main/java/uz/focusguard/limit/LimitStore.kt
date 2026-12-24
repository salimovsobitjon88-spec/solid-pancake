package uz.focusguard.limit

import android.app.usage.UsageEvents
import android.app.usage.UsageStatsManager
import android.content.Context
import android.os.SystemClock
import android.provider.Settings
import java.time.Instant
import java.time.ZoneId

enum class TrackedApp(val label: String, val packages: List<String>) {
    INSTAGRAM("Instagram", listOf("com.instagram.android")),
    TIKTOK("TikTok", listOf("com.zhiliaoapp.musically", "com.ss.android.ugc.trill"));

    companion object {
        fun ofPackage(p: String) = entries.firstOrNull { p in it.packages }
    }
}

const val LIMIT_MS = 2 * 60 * 60 * 1000L
const val BLOCK_MS = 24 * 60 * 60 * 1000L

data class LimitState(val usedMs: Long, val blockedMs: Long, val blockedUntil: Long) {
    val blocked get() = blockedMs > 0
    val leftMs get() = if (blocked) 0L else (LIMIT_MS - usedMs).coerceAtLeast(0)
}

/**
 * Vaqt aldashga qarshi: blok qoldig'i telefon soati bo'yicha emas, elapsedRealtime() bo'yicha kamayadi.
 * Qayta yoqilgandan keyin soatga faqat "avtomatik vaqt" yoqilgan bo'lsa ishoniladi.
 */
class LimitStore(private val context: Context) {
    private val p = context.getSharedPreferences("limits", Context.MODE_PRIVATE)

    @Synchronized
    private fun sync() {
        val elapsed = SystemClock.elapsedRealtime()
        val wall = System.currentTimeMillis()
        val boot = Settings.Global.getInt(context.contentResolver, Settings.Global.BOOT_COUNT, 0)
        val auto = Settings.Global.getInt(context.contentResolver, Settings.Global.AUTO_TIME, 0) == 1
        val lastElapsed = p.getLong("elapsed", -1)
        var trusted = p.getLong("trusted", wall)
        val delta = when {
            lastElapsed < 0 -> 0L
            boot == p.getInt("boot", boot) && elapsed >= lastElapsed -> elapsed - lastElapsed
            auto -> maxOf(elapsed, wall - trusted)
            else -> elapsed
        }
        trusted = if (auto || lastElapsed < 0) wall else trusted + delta
        val e = p.edit().putLong("elapsed", elapsed).putLong("trusted", trusted).putInt("boot", boot)
        for (t in TrackedApp.entries) {
            val left = p.getLong("block_${t.name}", 0)
            if (left > 0) e.putLong("block_${t.name}", (left - delta).coerceAtLeast(0))
        }
        // Kun faqat oldinga almashadi: soatni orqaga surish hisoblagichni nollamaydi.
        val today = Instant.ofEpochMilli(trusted).atZone(ZoneId.systemDefault()).toLocalDate().toEpochDay()
        if (today > p.getLong("day", -1)) {
            e.putLong("day", today)
            TrackedApp.entries.forEach { e.putLong("used_${it.name}", 0) }
        }
        e.apply()
    }

    @Synchronized
    fun state(t: TrackedApp): LimitState {
        sync()
        val left = p.getLong("block_${t.name}", 0)
        val until = if (left > 0) p.getLong("trusted", 0) + left else 0L
        return LimitState(p.getLong("used_${t.name}", 0), left, until)
    }

    /** Foydalanilgan vaqtni qo'shadi; limit tugasa 24 soatlik blok qo'yadi. */
    @Synchronized
    fun add(t: TrackedApp, ms: Long): LimitState {
        sync()
        val used = p.getLong("used_${t.name}", 0) + ms
        p.edit().putLong("used_${t.name}", used).apply()
        blockIfOver(t, used)
        return state(t)
    }

    private fun blockIfOver(t: TrackedApp, used: Long) {
        if (used >= LIMIT_MS && p.getLong("block_${t.name}", 0) <= 0 && p.getLong("blockDay_${t.name}", -1) != p.getLong("day", 0)) {
            p.edit().putLong("block_${t.name}", BLOCK_MS).putLong("blockDay_${t.name}", p.getLong("day", 0)).apply()
        }
    }

    /** UsageStats bo'yicha bugungi vaqt (xizmat o'chiq paytda ishlatilgani ham hisobga kiradi). */
    @Synchronized
    fun syncUsageStats() {
        sync()
        val manager = context.getSystemService(Context.USAGE_STATS_SERVICE) as UsageStatsManager
        val now = System.currentTimeMillis()
        val start = java.time.LocalDate.now().atStartOfDay(ZoneId.systemDefault()).toInstant().toEpochMilli()
        if (java.time.LocalDate.now().toEpochDay() != p.getLong("day", -1)) return
        val events = manager.queryEvents(start, now)
        val event = UsageEvents.Event()
        val open = HashMap<String, Long>()
        val total = HashMap<TrackedApp, Long>()
        while (events.hasNextEvent()) {
            events.getNextEvent(event)
            val target = TrackedApp.ofPackage(event.packageName) ?: continue
            val key = event.packageName + "/" + event.className
            if (event.eventType == UsageEvents.Event.ACTIVITY_RESUMED) {
                open[key] = event.timeStamp
            } else if (event.eventType == UsageEvents.Event.ACTIVITY_PAUSED) {
                open.remove(key)?.let { total[target] = (total[target] ?: 0) + event.timeStamp - it }
            }
        }
        for ((t, ms) in total) {
            val used = maxOf(ms, p.getLong("used_${t.name}", 0))
            p.edit().putLong("used_${t.name}", used).apply()
            blockIfOver(t, used)
        }
    }
}
