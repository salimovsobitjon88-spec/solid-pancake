package uz.focusguard.extra

import android.content.Context
import android.os.SystemClock
import android.provider.Settings

/** "Men dars qilyapman": 1 soat YouTube va Instagram yopiq, bekor qilib bo'lmaydi. */
object Study {
    const val LENGTH = 60 * 60 * 1000L
    val APPS = setOf("com.google.android.youtube", "com.google.android.apps.youtube.music", "com.instagram.android", "com.instagram.lite")

    private fun p(c: Context) = c.getSharedPreferences("study", Context.MODE_PRIVATE)
    private fun boot(c: Context) = Settings.Global.getInt(c.contentResolver, Settings.Global.BOOT_COUNT, 0)

    fun start(c: Context) {
        p(c).edit()
            .putLong("elapsedEnd", SystemClock.elapsedRealtime() + LENGTH)
            .putLong("wallEnd", System.currentTimeMillis() + LENGTH)
            .putInt("boot", boot(c))
            .apply()
    }

    /** Telefon o'chib yonmagan bo'lsa soatni o'zgartirish ta'sir qilmaydi. */
    fun leftMs(c: Context): Long {
        val s = p(c)
        if (!s.contains("boot")) return 0
        val left = if (s.getInt("boot", 0) == boot(c)) s.getLong("elapsedEnd", 0) - SystemClock.elapsedRealtime()
        else s.getLong("wallEnd", 0) - System.currentTimeMillis()
        return left.coerceIn(0, LENGTH)
    }

    fun isBlockedUrl(raw: String): Boolean {
        val host = raw.trim().lowercase().removePrefix("https://").removePrefix("http://")
            .substringBefore('/').substringBefore('?')
        return !host.contains(' ') && listOf("youtube.com", "youtu.be", "instagram.com").any { host == it || host.endsWith(".$it") }
    }
}
