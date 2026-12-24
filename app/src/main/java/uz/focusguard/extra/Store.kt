package uz.focusguard.extra

import android.content.Context
import org.json.JSONArray
import org.json.JSONObject
import java.time.LocalDate

data class Lesson(val id: Int, val day: Int, val minute: Int, val subject: String, val room: String)
data class Habit(val id: Int, val name: String, val days: Set<Long>) {
    fun streak(): Int {
        val today = LocalDate.now().toEpochDay()
        var d = if (today in days) today else today - 1
        var n = 0
        while (d in days) { n++; d-- }
        return n
    }
}

/** Qo'shimcha bo'limlar ma'lumoti (zaxira nusxaga ham kiradi). */
class ExtraStore(context: Context) {
    val prefs = context.getSharedPreferences("extra", Context.MODE_PRIVATE)

    private fun array(key: String) = JSONArray(prefs.getString(key, "[]"))
    private fun save(key: String, list: List<JSONObject>) = prefs.edit().putString(key, JSONArray(list).toString()).apply()

    var lessons: List<Lesson>
        get() = array("lessons").let { a ->
            List(a.length()) { a.getJSONObject(it) }.map {
                Lesson(it.getInt("id"), it.getInt("day"), it.getInt("minute"), it.getString("subject"), it.getString("room"))
            }
        }
        set(v) = save("lessons", v.map { JSONObject().put("id", it.id).put("day", it.day).put("minute", it.minute).put("subject", it.subject).put("room", it.room) })

    var habits: List<Habit>
        get() = array("habits").let { a ->
            List(a.length()) { a.getJSONObject(it) }.map { o ->
                val d = o.getJSONArray("days")
                Habit(o.getInt("id"), o.getString("name"), List(d.length()) { d.getLong(it) }.toSet())
            }
        }
        set(v) = save("habits", v.map { JSONObject().put("id", it.id).put("name", it.name).put("days", JSONArray(it.days.toList())) })

    /** Ilova paketi -> kunlik daqiqa. */
    var appLimits: Map<String, Int>
        get() = JSONObject(prefs.getString("appLimits", "{}")!!).let { o -> o.keys().asSequence().associateWith { o.getInt(it) } }
        set(v) = prefs.edit().putString("appLimits", JSONObject(v).toString()).apply()

    var budget: Long
        get() = prefs.getLong("budget", 0)
        set(v) = prefs.edit().putLong("budget", v).apply()

    var focusApps: Set<String>
        get() = prefs.getStringSet("focusApps", setOf("com.instagram.android", "com.zhiliaoapp.musically", "com.ss.android.ugc.trill", "com.google.android.youtube"))!!.toSet()
        set(v) = prefs.edit().putStringSet("focusApps", v).apply()

    fun mood(date: String): Int = prefs.getInt("mood_$date", 0)
    fun setMood(date: String, v: Int) = prefs.edit().putInt("mood_$date", v).apply()

    // Ota-onaga hisobot sozlamalari
    var reportOn: Boolean
        get() = prefs.getBoolean("reportOn", false)
        set(v) = prefs.edit().putBoolean("reportOn", v).apply()
    var reportMinute: Int
        get() = prefs.getInt("reportMinute", 20 * 60)
        set(v) = prefs.edit().putInt("reportMinute", v).apply()
    var childName: String
        get() = prefs.getString("childName", "Farzandingiz")!!
        set(v) = prefs.edit().putString("childName", v).apply()
}
