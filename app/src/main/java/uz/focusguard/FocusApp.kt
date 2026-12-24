package uz.focusguard

import android.app.Application
import uz.focusguard.alarm.Alarms
import uz.focusguard.data.AppDatabase
import uz.focusguard.data.SecureStore

class FocusApp : Application() {
    val db by lazy { AppDatabase.create(this) }
    val secure by lazy { SecureStore(this) }

    /** Fayl tanlash yoki sozlamalarga o'tishda ilova qayta qulflanmasligi uchun. */
    var skipLockOnce = false

    override fun onCreate() {
        super.onCreate()
        Alarms.createChannels(this)
        Alarms.scheduleDiary(this)
    }
}
