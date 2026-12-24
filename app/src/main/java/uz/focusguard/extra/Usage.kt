package uz.focusguard.extra

import android.app.usage.UsageEvents
import android.app.usage.UsageStatsManager
import android.content.Context
import android.content.Intent
import java.time.LocalDate
import java.time.ZoneId

/** Ilovalar bo'yicha foydalanish vaqti (millisekund). */
fun usageOn(context: Context, date: LocalDate): Map<String, Long> {
    val zone = ZoneId.systemDefault()
    val from = date.atStartOfDay(zone).toInstant().toEpochMilli()
    val to = minOf(date.plusDays(1).atStartOfDay(zone).toInstant().toEpochMilli(), System.currentTimeMillis())
    if (to <= from) return emptyMap()
    val manager = context.getSystemService(Context.USAGE_STATS_SERVICE) as UsageStatsManager
    val events = manager.queryEvents(from, to)
    val event = UsageEvents.Event()
    val total = HashMap<String, Long>()
    var current: String? = null
    var currentPkg = ""
    var since = 0L
    fun close(at: Long) {
        if (current != null) total[currentPkg] = (total[currentPkg] ?: 0) + (at - since)
        current = null
    }
    while (events.hasNextEvent()) {
        events.getNextEvent(event)
        val key = event.packageName + "/" + event.className
        when (event.eventType) {
            UsageEvents.Event.ACTIVITY_RESUMED -> {
                close(event.timeStamp)
                current = key; currentPkg = event.packageName; since = event.timeStamp
            }
            UsageEvents.Event.ACTIVITY_PAUSED -> if (key == current) close(event.timeStamp)
            UsageEvents.Event.SCREEN_NON_INTERACTIVE -> close(event.timeStamp)
        }
    }
    close(to)
    return total
}

fun launcherApps(context: Context): List<Pair<String, String>> {
    val pm = context.packageManager
    return pm.queryIntentActivities(Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_LAUNCHER), 0)
        .map { it.activityInfo }
        .distinctBy { it.packageName }
        .filter { it.packageName != context.packageName }
        .map { it.packageName to it.loadLabel(pm).toString() }
        .sortedBy { it.second.lowercase() }
}
