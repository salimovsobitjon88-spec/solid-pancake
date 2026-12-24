package uz.focusguard.extra

import android.content.Context
import android.graphics.Bitmap
import android.net.Uri
import org.json.JSONArray
import org.json.JSONObject
import uz.focusguard.FocusApp
import uz.focusguard.alarm.Alarms
import uz.focusguard.data.DiaryEntity
import uz.focusguard.data.TaskEntity
import uz.focusguard.data.TxEntity
import uz.focusguard.diary.decode
import uz.focusguard.diary.renderBitmap
import java.io.File

/** PIN, bot tokeni va limit hisoblagichlari zaxiraga kirmaydi. */
object Backup {
    private fun dump(c: Context, name: String) = JSONObject().apply {
        c.getSharedPreferences(name, Context.MODE_PRIVATE).all.forEach { (k, v) ->
            when (v) {
                is Set<*> -> put(k, JSONObject().put("set", JSONArray(v.toList())))
                is Long -> put(k, JSONObject().put("long", v))
                else -> put(k, v)
            }
        }
    }

    private fun load(c: Context, name: String, o: JSONObject) {
        val e = c.getSharedPreferences(name, Context.MODE_PRIVATE).edit()
        o.keys().forEach { k ->
            when (val v = o.get(k)) {
                is Boolean -> e.putBoolean(k, v)
                is Int -> e.putInt(k, v)
                is String -> e.putString(k, v)
                is JSONObject -> if (v.has("long")) e.putLong(k, v.getLong("long"))
                else v.getJSONArray("set").let { a -> e.putStringSet(k, List(a.length()) { a.getString(it) }.toSet()) }
            }
        }
        e.apply()
    }

    private fun <T> JSONArray.map(f: (JSONObject) -> T) = List(length()) { f(getJSONObject(it)) }

    suspend fun export(c: Context, uri: Uri) {
        val db = (c.applicationContext as FocusApp).db
        val root = JSONObject()
        root.put("tasks", JSONArray(db.tasks().list().map {
            JSONObject().put("id", it.id).put("title", it.title).put("time", it.timeMillis).put("daily", it.daily)
                .put("alarm", it.alarm).put("done", it.doneDay ?: "")
        }))
        root.put("tx", JSONArray(db.tx().list().map {
            JSONObject().put("id", it.id).put("income", it.income).put("amount", it.amount).put("category", it.category)
                .put("note", it.note).put("date", it.dateMillis)
        }))
        root.put("diary", JSONArray(db.diary().list().map {
            JSONObject().put("date", it.date).put("title", it.title).put("text", it.text).put("strokes", it.strokes)
                .put("grid", it.grid).put("updated", it.updatedAt)
        }))
        root.put("extra", dump(c, "extra"))
        root.put("sleep", dump(c, "sleep"))
        c.contentResolver.openOutputStream(uri, "wt")!!.bufferedWriter().use { it.write(root.toString()) }
    }

    suspend fun restore(c: Context, uri: Uri) {
        val db = (c.applicationContext as FocusApp).db
        val root = JSONObject(c.contentResolver.openInputStream(uri)!!.bufferedReader().use { it.readText() })
        val tasks = root.getJSONArray("tasks").map {
            TaskEntity(it.getLong("id"), it.getString("title"), it.getLong("time"), it.getBoolean("daily"),
                it.getBoolean("alarm"), it.getString("done").ifEmpty { null })
        }
        val tx = root.getJSONArray("tx").map {
            TxEntity(it.getLong("id"), it.getBoolean("income"), it.getLong("amount"), it.getString("category"),
                it.getString("note"), it.getLong("date"))
        }
        val dir = File(c.filesDir, "diary").apply { mkdirs() }
        val diary = root.getJSONArray("diary").map {
            val date = java.time.LocalDate.parse(it.getString("date")).toString()
            DiaryEntity(date, it.getString("title"), it.getString("text"), it.getString("strokes"),
                File(dir, "$date.png").absolutePath, it.getBoolean("grid"), it.getLong("updated"))
        }
        tasks.forEach { db.tasks().upsert(it); Alarms.scheduleTask(c, it) }
        tx.forEach { db.tx().put(it) }
        diary.forEach { d ->
            db.diary().upsert(d)
            File(d.pngPath).outputStream().use { renderBitmap(decode(d.strokes), d.grid).compress(Bitmap.CompressFormat.PNG, 100, it) }
        }
        load(c, "extra", root.getJSONObject("extra"))
        load(c, "sleep", root.getJSONObject("sleep"))
        Lessons.scheduleAll(c)
    }
}
