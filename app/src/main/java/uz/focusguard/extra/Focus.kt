package uz.focusguard.extra

import android.app.AlarmManager
import android.app.Notification
import android.app.NotificationManager
import android.app.PendingIntent
import android.content.Context
import android.content.Intent
import android.os.SystemClock
import uz.focusguard.R
import uz.focusguard.alarm.AlarmReceiver
import uz.focusguard.alarm.Alarms
import java.time.DayOfWeek
import java.time.LocalDate
import java.time.LocalDateTime
import java.time.LocalTime
import java.time.ZoneId
import java.time.temporal.TemporalAdjusters

/** Pomodoro: elapsedRealtime bo'yicha, soatni o'zgartirish ta'sir qilmaydi. */
object Focus {
    private fun p(c: Context) = c.getSharedPreferences("focus", Context.MODE_PRIVATE)

    fun leftMs(c: Context): Long {
        val left = p(c).getLong("until", 0) - SystemClock.elapsedRealtime()
        return if (left in 0..p(c).getLong("length", 0)) left else 0
    }

    fun isWork(c: Context) = p(c).getBoolean("work", true)

    private fun pending(c: Context) = PendingIntent.getBroadcast(
        c, 3, Intent(c, AlarmReceiver::class.java).setAction("focus"),
        PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
    )

    fun start(c: Context, minutes: Int, work: Boolean) {
        val length = minutes * 60_000L
        val end = SystemClock.elapsedRealtime() + length
        p(c).edit().putLong("until", end).putLong("length", length).putBoolean("work", work).apply()
        val am = c.getSystemService(AlarmManager::class.java)
        if (android.os.Build.VERSION.SDK_INT < 31 || am.canScheduleExactAlarms())
            am.setExactAndAllowWhileIdle(AlarmManager.ELAPSED_REALTIME_WAKEUP, end, pending(c))
        else am.setAndAllowWhileIdle(AlarmManager.ELAPSED_REALTIME_WAKEUP, end, pending(c))
    }

    fun stop(c: Context) {
        p(c).edit().putLong("until", 0).apply()
        c.getSystemService(AlarmManager::class.java).cancel(pending(c))
    }

    fun finished(c: Context) =
        notify(c, 3, "Taymer tugadi", if (isWork(c)) "Barakalla! Tanaffus qiling." else "Tanaffus tugadi, ishga qayting.")

    fun notify(c: Context, id: Int, title: String, text: String) {
        val n = Notification.Builder(c, Alarms.CH_DIARY)
            .setSmallIcon(R.drawable.ic_shield)
            .setContentTitle(title)
            .setContentText(text)
            .setStyle(Notification.BigTextStyle().bigText(text))
            .setAutoCancel(true)
            .build()
        c.getSystemService(NotificationManager::class.java).notify(id, n)
    }
}

/** Dars boshlanishidan 10 daqiqa oldin haftalik eslatma. */
object Lessons {
    private fun pending(c: Context, id: Int) = PendingIntent.getBroadcast(
        c, 500_000 + id, Intent(c, AlarmReceiver::class.java).setAction("lesson").putExtra("id", id.toLong()),
        PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
    )

    fun schedule(c: Context, l: Lesson) {
        val time = LocalTime.of(l.minute / 60, l.minute % 60)
        var lesson: LocalDateTime = LocalDate.now().with(TemporalAdjusters.nextOrSame(DayOfWeek.of(l.day))).atTime(time)
        if (!lesson.minusMinutes(10).isAfter(LocalDateTime.now())) lesson = lesson.plusWeeks(1)
        val at = lesson.minusMinutes(10).atZone(ZoneId.systemDefault()).toInstant().toEpochMilli()
        val am = c.getSystemService(AlarmManager::class.java)
        if (android.os.Build.VERSION.SDK_INT < 31 || am.canScheduleExactAlarms())
            am.setExactAndAllowWhileIdle(AlarmManager.RTC_WAKEUP, at, pending(c, l.id))
        else am.setAndAllowWhileIdle(AlarmManager.RTC_WAKEUP, at, pending(c, l.id))
    }

    fun cancel(c: Context, id: Int) = c.getSystemService(AlarmManager::class.java).cancel(pending(c, id))

    fun scheduleAll(c: Context) = ExtraStore(c).lessons.forEach { schedule(c, it) }

    fun remind(c: Context, id: Int) {
        val l = ExtraStore(c).lessons.firstOrNull { it.id == id } ?: return
        Focus.notify(c, 500_000 + id, "10 daqiqadan keyin dars", "${l.subject} ${l.room}".trim())
        schedule(c, l)
    }
}
