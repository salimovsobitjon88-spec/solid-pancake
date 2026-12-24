package uz.focusguard.data

import android.content.Context
import androidx.datastore.preferences.core.edit
import androidx.datastore.preferences.core.intPreferencesKey
import androidx.datastore.preferences.preferencesDataStore
import kotlinx.coroutines.flow.map

private val Context.dataStore by preferencesDataStore("settings")

/** 0 = tizim, 1 = yorug', 2 = qorong'u */
object ThemeStore {
    private val KEY = intPreferencesKey("theme")
    fun mode(c: Context) = c.dataStore.data.map { it[KEY] ?: 0 }
    suspend fun set(c: Context, v: Int) { c.dataStore.edit { it[KEY] = v } }
}
