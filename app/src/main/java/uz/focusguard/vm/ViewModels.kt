package uz.focusguard.vm

import android.app.Application
import android.graphics.Bitmap
import android.net.Uri
import androidx.lifecycle.AndroidViewModel
import androidx.lifecycle.viewModelScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.flow.SharingStarted
import kotlinx.coroutines.flow.stateIn
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import uz.focusguard.FocusApp
import uz.focusguard.alarm.Alarms
import uz.focusguard.data.*
import uz.focusguard.diary.*
import uz.focusguard.ui.shortDate
import java.io.File

class PlanViewModel(app: Application) : AndroidViewModel(app) {
    private val dao = (app as FocusApp).db.tasks()
    val tasks = dao.all().stateIn(viewModelScope, SharingStarted.WhileSubscribed(5000), emptyList())

    fun save(t: TaskEntity) = viewModelScope.launch {
        val id = dao.upsert(t)
        Alarms.scheduleTask(getApplication(), if (t.id == 0L) t.copy(id = id) else t)
    }

    fun delete(t: TaskEntity) = viewModelScope.launch {
        Alarms.cancelTask(getApplication(), t.id)
        dao.delete(t)
    }
}

class FinanceViewModel(app: Application) : AndroidViewModel(app) {
    private val dao = (app as FocusApp).db.tx()
    val items = dao.all().stateIn(viewModelScope, SharingStarted.WhileSubscribed(5000), emptyList())

    fun add(t: TxEntity) = viewModelScope.launch { dao.insert(t) }
    fun delete(t: TxEntity) = viewModelScope.launch { dao.delete(t) }

    fun exportCsv(uri: Uri) {
        val rows = items.value
        viewModelScope.launch(Dispatchers.IO) {
            fun q(s: String) = "\"" + (if (s.startsWith("=") || s.startsWith("+") || s.startsWith("@")) "'$s" else s).replace("\"", "\"\"") + "\""
            getApplication<Application>().contentResolver.openOutputStream(uri)?.bufferedWriter()?.use { w ->
                w.write("\uFEFFSana,Turi,Summa,Kategoriya,Izoh\n")
                rows.forEach {
                    w.write("${shortDate(it.dateMillis)},${if (it.income) "Kirim" else "Chiqim"},${it.amount},${q(it.category)},${q(it.note)}\n")
                }
            }
        }
    }
}

class DiaryViewModel(app: Application) : AndroidViewModel(app) {
    private val dao = (app as FocusApp).db.diary()
    val entries = dao.all().stateIn(viewModelScope, SharingStarted.WhileSubscribed(5000), emptyList())

    suspend fun load(date: String) = dao.get(date)

    fun save(date: String, title: String, text: String, strokes: List<Stroke>, grid: Boolean) {
        viewModelScope.launch {
            val png = withContext(Dispatchers.IO) {
                val dir = File(getApplication<Application>().filesDir, "diary").apply { mkdirs() }
                val file = File(dir, "$date.png")
                file.outputStream().use { renderBitmap(strokes, grid).compress(Bitmap.CompressFormat.PNG, 100, it) }
                File(dir, "$date.txt").writeText("$title\n\n$text")
                file.absolutePath
            }
            dao.upsert(DiaryEntity(date, title, text, encode(strokes), png, grid, System.currentTimeMillis()))
        }
    }

    fun export(uri: Uri, pdf: Boolean, date: String, title: String, text: String, strokes: List<Stroke>, grid: Boolean) {
        viewModelScope.launch(Dispatchers.IO) {
            getApplication<Application>().contentResolver.openOutputStream(uri)?.use {
                if (pdf) writePdf(it, date, title, text, strokes, grid)
                else renderBitmap(strokes, grid).compress(Bitmap.CompressFormat.PNG, 100, it)
            }
        }
    }
}
