package uz.focusguard.extra

import android.content.Context
import org.json.JSONObject
import uz.focusguard.FocusApp
import java.net.HttpURLConnection
import java.net.URL
import java.net.URLEncoder
import java.time.LocalDate
import java.time.LocalTime

/** Faqat fon oqimida chaqiriladi. */
object Telegram {
    private fun call(token: String, method: String, body: String?): JSONObject? = runCatching {
        val c = URL("https://api.telegram.org/bot$token/$method").openConnection() as HttpURLConnection
        c.connectTimeout = 10_000
        c.readTimeout = 10_000
        if (body != null) {
            c.doOutput = true
            c.outputStream.use { it.write(body.toByteArray()) }
        }
        val text = c.inputStream.bufferedReader().use { it.readText() }
        JSONObject(text).takeIf { it.optBoolean("ok") }
    }.getOrNull()

    fun send(token: String, chat: String, message: String): Boolean =
        call(token, "sendMessage", "chat_id=${URLEncoder.encode(chat, "UTF-8")}&text=${URLEncoder.encode(message, "UTF-8")}") != null

    /** Botga oxirgi yozgan odamning chat ID si. */
    fun findChat(token: String): String? {
        val result = call(token, "getUpdates", null)?.optJSONArray("result") ?: return null
        for (i in result.length() - 1 downTo 0) {
            val chat = result.getJSONObject(i).optJSONObject("message")?.optJSONObject("chat") ?: continue
            return chat.getLong("id").toString()
        }
        return null
    }

    fun report(context: Context): String {
        val store = ExtraStore(context)
        val used = usageOn(context, LocalDate.now())
        val names = launcherApps(context).toMap()
        val lines = store.appLimits.map { (pkg, limit) ->
            "• ${names[pkg] ?: pkg}: ${(used[pkg] ?: 0) / 60000} daqiqa (limit $limit)"
        }
        return "${store.childName}: bugun (${LocalDate.now()}) foydalangan vaqt\n" +
            if (lines.isEmpty()) "Limitga qo'yilgan ilova yo'q." else lines.joinToString("\n")
    }

    /** Kunlik hisobot va limit tugaganda xabar. Internet bo'lmasa keyingi safar qayta yuboriladi. */
    fun tick(context: Context) {
        val store = ExtraStore(context)
        if (!store.reportOn) return
        val secure = (context.applicationContext as FocusApp).secure
        val token = secure.botToken
        val chat = secure.chatId
        if (token.isEmpty() || chat.isEmpty()) return
        val today = LocalDate.now().toString()
        val used = usageOn(context, LocalDate.now())
        val names = launcherApps(context).toMap()
        store.appLimits.forEach { (pkg, limit) ->
            val key = "told_$pkg"
            if ((used[pkg] ?: 0) >= limit * 60_000L && store.prefs.getString(key, "") != today) {
                if (send(token, chat, "${store.childName}: ${names[pkg] ?: pkg} uchun bugungi $limit daqiqalik limit tugadi."))
                    store.prefs.edit().putString(key, today).apply()
            }
        }
        val now = LocalTime.now().let { it.hour * 60 + it.minute }
        if (now >= store.reportMinute && store.prefs.getString("reported", "") != today) {
            if (send(token, chat, report(context))) store.prefs.edit().putString("reported", today).apply()
        }
    }
}
