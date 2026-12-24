package uz.focusguard.data

import android.content.Context
import android.os.SystemClock
import android.util.Base64
import androidx.security.crypto.EncryptedSharedPreferences
import androidx.security.crypto.MasterKey
import java.security.SecureRandom
import javax.crypto.SecretKeyFactory
import javax.crypto.spec.PBEKeySpec

/** PIN va qulflangan ilovalar ro'yxati shifrlangan holda saqlanadi. */
class SecureStore(context: Context) {
    private val prefs = EncryptedSharedPreferences.create(
        context,
        "secure",
        MasterKey.Builder(context).setKeyScheme(MasterKey.KeyScheme.AES256_GCM).build(),
        EncryptedSharedPreferences.PrefKeyEncryptionScheme.AES256_SIV,
        EncryptedSharedPreferences.PrefValueEncryptionScheme.AES256_GCM
    )

    var lockedApps: Set<String>
        get() = prefs.getStringSet("locked", emptySet())!!.toSet()
        set(v) { prefs.edit().putStringSet("locked", v).apply() }

    var botToken: String
        get() = prefs.getString("botToken", "")!!
        set(v) { prefs.edit().putString("botToken", v).apply() }

    var chatId: String
        get() = prefs.getString("chatId", "")!!
        set(v) { prefs.edit().putString("chatId", v).apply() }

    var onboarded: Boolean
        get() = prefs.getBoolean("onboarded", false)
        set(v) { prefs.edit().putBoolean("onboarded", v).apply() }

    val hasPin: Boolean get() = prefs.contains("pin")

    private fun hash(pin: String, salt: ByteArray): String {
        val spec = PBEKeySpec(pin.toCharArray(), salt, 40_000, 256)
        val bytes = SecretKeyFactory.getInstance("PBKDF2WithHmacSHA256").generateSecret(spec).encoded
        return Base64.encodeToString(bytes, Base64.NO_WRAP)
    }

    fun setPin(pin: String) {
        val salt = ByteArray(16).also { SecureRandom().nextBytes(it) }
        prefs.edit()
            .putString("salt", Base64.encodeToString(salt, Base64.NO_WRAP))
            .putString("pin", hash(pin, salt))
            .apply()
    }

    /** Kutish kerak bo'lgan millisekund (ko'p noto'g'ri urinishdan keyin). */
    fun waitMillis(): Long = (prefs.getLong("lockUntil", 0) - SystemClock.elapsedRealtime()).coerceIn(0, 30_000)

    fun checkPin(pin: String): Boolean {
        if (waitMillis() > 0) return false
        val salt = Base64.decode(prefs.getString("salt", "")!!, Base64.NO_WRAP)
        val ok = hash(pin, salt) == prefs.getString("pin", null)
        val fails = if (ok) 0 else prefs.getInt("fails", 0) + 1
        val e = prefs.edit().putInt("fails", fails)
        if (fails >= 5) e.putLong("lockUntil", SystemClock.elapsedRealtime() + 30_000)
        e.apply()
        return ok
    }
}
