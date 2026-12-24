package uz.focusguard.alarm

import android.app.*
import android.content.Context
import android.content.Intent
import android.media.AudioAttributes
import android.media.RingtoneManager
import uz.focusguard.MainActivity
import uz.focusguard.R
import uz.focusguard.data.TaskEntity
import java.time.*

object Alarms {
    const val CH_ALARM = "alarm"
    const val CH_DIARY = "diary"
    private const val DIARY_REQUEST = 1

    fun createChannels(c: Context) {
        val nm = c.getSystemService(NotificationManager::class.java)
        val alarm = NotificationChannel(CH_ALARM, "Budilnik", NotificationManager.IMPORTANCE_HIGH).apply {
            setSound(
                RingtoneManager.getDefaultUri(RingtoneManager.TYPE_ALARM),
                AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_ALARM).build()
            )
            enableVibration(true)
            vibrationPattern = longArrayOf(0, 800, 500, 800)
        }
        nm.createNotificationChannel(alarm)
        nm.createNotificationChannel(NotificationChannel(CH_DIARY, "Kundalik eslatma", NotificationManager.IMPORTANCE_HIGH))
    }

    private fun taskPending(c: Context, id: Long): PendingIntent = PendingIntent.getBroadcast(
        c, (1000 + id).toInt(), Intent(c, AlarmReceiver::class.java).setAction("task").putExtra("id", id),
        PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
    )

    private fun set(c: Context, at: Long, pi: PendingIntent) {
        val am = c.getSystemService(AlarmManager::class.java)
        if (android.os.Build.VERSION.SDK_INT < 31 || am.canScheduleExactAlarms())
            am.setExactAndAllowWhileIdle(AlarmManager.RTC_WAKEUP, at, pi)
        else am.setAndAllowWhileIdle(AlarmManager.RTC_WAKEUP, at, pi)
    }

    private fun nextDaily(time: LocalTime): Long {
        var next = LocalDate.now().atTime(time)
        if (!next.isAfter(LocalDateTime.now())) next = next.plusDays(1)
        return next.atZone(ZoneId.systemDefault()).toInstant().toEpochMilli()
    }

    fun scheduleTask(c: Context, t: TaskEntity) {
        cancelTask(c, t.id)
        if (!t.alarm) return
        val at = if (t.daily) nextDaily(Instant.ofEpochMilli(t.timeMillis).atZone(ZoneId.systemDefault()).toLocalTime()) else t.timeMillis
        if (!t.daily && (t.doneDay != null || at <= System.currentTimeMillis())) return
        set(c, at, taskPending(c, t.id))
    }

    fun cancelTask(c: Context, id: Long) = c.getSystemService(AlarmManager::class.java).cancel(taskPending(c, id))

    fun scheduleDiary(c: Context) {
        val pi = PendingIntent.getBroadcast(
            c, DIARY_REQUEST, Intent(c, AlarmReceiver::class.java).setAction("diary"),
            PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
        )
        set(c, nextDaily(LocalTime.of(22, 0)), pi)
    }

    fun showDiary(c: Context) {
        val text = "Xo'sh, bu kun hayotingizda nimalar sodir bo'ldi? Xohlasangiz yondaftarga yozib qo'ying."
        val open = PendingIntent.getActivity(
            c, 2, Intent(c, MainActivity::class.java).putExtra("route", "diary")
                .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_SINGLE_TOP),
            PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
        )
        val n = Notification.Builder(c, CH_DIARY)
            .setSmallIcon(R.drawable.ic_shield)
            .setContentTitle("Kundalik yon daftar")
            .setContentText(text)
            .setStyle(Notification.BigTextStyle().bigText(text))
            .setContentIntent(open)
            .setAutoCancel(true)
            .build()
        c.getSystemService(NotificationManager::class.java).notify(2, n)
    }

    fun showAlarm(c: Context, id: Long, title: String) {
        val full = PendingIntent.getActivity(
            c, (1000 + id).toInt(), Intent(c, AlarmActivity::class.java).putExtra("id", id).putExtra("title", title)
                .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK),
            PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
        )
        val stop = PendingIntent.getBroadcast(
            c, (1000 + id).toInt(), Intent(c, AlarmReceiver::class.java).setAction("stop").putExtra("id", id),
            PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
        )
        val n = Notification.Builder(c, CH_ALARM)
            .setSmallIcon(R.drawable.ic_shield)
            .setContentTitle("Budilnik")
            .setContentText(title)
            .setCategory(Notification.CATEGORY_ALARM)
            .setContentIntent(full)
            .setFullScreenIntent(full, true)
            .setDeleteIntent(stop)
            .addAction(Notification.Action.Builder(null, "To'xtatish", stop).build())
            .setTimeoutAfter(5 * 60 * 1000)
            .build()
        n.flags = n.flags or Notification.FLAG_INSISTENT
        c.getSystemService(NotificationManager::class.java).notify((1000 + id).toInt(), n)
    }

    fun stop(c: Context, id: Long) = c.getSystemService(NotificationManager::class.java).cancel((1000 + id).toInt())
}
