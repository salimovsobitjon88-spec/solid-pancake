package uz.focusguard.alarm

import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import uz.focusguard.FocusApp
import uz.focusguard.extra.Focus
import uz.focusguard.extra.Lessons
import uz.focusguard.limit.LimitStore
import uz.focusguard.limit.TrackedApp

class AlarmReceiver : BroadcastReceiver() {
    override fun onReceive(context: Context, intent: Intent) {
        val id = intent.getLongExtra("id", 0)
        when (intent.action) {
            "diary" -> { Alarms.showDiary(context); Alarms.scheduleDiary(context) }
            "stop" -> Alarms.stop(context, id)
            "focus" -> Focus.finished(context)
            "lesson" -> Lessons.remind(context, id.toInt())
            "task" -> {
                val result = goAsync()
                CoroutineScope(Dispatchers.IO).launch {
                    try {
                        val task = (context.applicationContext as FocusApp).db.tasks().get(id)
                        if (task != null) {
                            Alarms.showAlarm(context, task.id, task.title)
                            if (task.daily) Alarms.scheduleTask(context, task)
                        }
                    } finally { result.finish() }
                }
            }
        }
    }
}

class BootReceiver : BroadcastReceiver() {
    override fun onReceive(context: Context, intent: Intent) {
        // Blok qoldig'ini darhol yangilaydi (vaqt o'zgartirilganda ham).
        TrackedApp.entries.forEach { LimitStore(context).state(it) }
        Alarms.scheduleDiary(context)
        Lessons.scheduleAll(context)
        val result = goAsync()
        CoroutineScope(Dispatchers.IO).launch {
            try {
                (context.applicationContext as FocusApp).db.tasks().list().forEach { Alarms.scheduleTask(context, it) }
            } finally { result.finish() }
        }
    }
}
