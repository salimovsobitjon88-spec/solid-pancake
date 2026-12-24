package uz.focusguard.diary

import android.graphics.*
import android.graphics.pdf.PdfDocument
import android.text.Layout
import android.text.StaticLayout
import android.text.TextPaint
import org.json.JSONArray
import org.json.JSONObject
import java.io.OutputStream

/** Sahifa o'lchami mantiqiy birlikda (A4 nisbati), shuning uchun har ekranda bir xil chiqadi. */
const val PAGE_W = 1000f
const val PAGE_H = 1414f

data class Stroke(val color: Int, val width: Float, val eraser: Boolean, val points: List<Pair<Float, Float>>)

fun encode(strokes: List<Stroke>): String = JSONArray().apply {
    strokes.forEach { s ->
        put(JSONObject().put("c", s.color).put("w", s.width.toDouble()).put("e", s.eraser)
            .put("p", JSONArray().apply { s.points.forEach { put(it.first.toDouble()); put(it.second.toDouble()) } }))
    }
}.toString()

fun decode(json: String): List<Stroke> = runCatching {
    val a = JSONArray(json)
    List(a.length()) { i ->
        val o = a.getJSONObject(i)
        val p = o.getJSONArray("p")
        Stroke(o.getInt("c"), o.getDouble("w").toFloat(), o.getBoolean("e"),
            List(p.length() / 2) { p.getDouble(it * 2).toFloat() to p.getDouble(it * 2 + 1).toFloat() })
    }
}.getOrDefault(emptyList())

private fun drawPage(canvas: Canvas, strokes: List<Stroke>, grid: Boolean) {
    canvas.drawColor(Color.WHITE)
    val line = Paint().apply { color = Color.rgb(190, 210, 235); strokeWidth = 1.5f }
    var y = 70f
    while (y < PAGE_H) { canvas.drawLine(0f, y, PAGE_W, y, line); y += 55f }
    if (grid) { var x = 55f; while (x < PAGE_W) { canvas.drawLine(x, 0f, x, PAGE_H, line); x += 55f } }
    // Alohida qatlam: o'chirgich daftar chiziqlarini o'chirmaydi.
    val layer = canvas.saveLayer(0f, 0f, PAGE_W, PAGE_H, null)
    val paint = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        style = Paint.Style.STROKE; strokeCap = Paint.Cap.ROUND; strokeJoin = Paint.Join.ROUND
    }
    for (s in strokes) {
        if (s.points.isEmpty()) continue
        paint.color = s.color
        paint.strokeWidth = s.width
        paint.xfermode = if (s.eraser) PorterDuffXfermode(PorterDuff.Mode.CLEAR) else null
        val path = Path()
        path.moveTo(s.points[0].first, s.points[0].second)
        path.lineTo(s.points[0].first + 0.1f, s.points[0].second)
        s.points.drop(1).forEach { path.lineTo(it.first, it.second) }
        canvas.drawPath(path, paint)
    }
    canvas.restoreToCount(layer)
}

fun renderBitmap(strokes: List<Stroke>, grid: Boolean): Bitmap {
    val bitmap = Bitmap.createBitmap(PAGE_W.toInt(), PAGE_H.toInt(), Bitmap.Config.ARGB_8888)
    drawPage(Canvas(bitmap), strokes, grid)
    return bitmap
}

fun writePdf(out: OutputStream, date: String, title: String, text: String, strokes: List<Stroke>, grid: Boolean) {
    val pdf = PdfDocument()
    var number = 1
    fun info() = PdfDocument.PageInfo.Builder(PAGE_W.toInt(), PAGE_H.toInt(), number++).create()
    val first = pdf.startPage(info())
    first.canvas.drawBitmap(renderBitmap(strokes, grid), 0f, 0f, null)
    pdf.finishPage(first)
    if (title.isNotBlank() || text.isNotBlank()) {
        val paint = TextPaint(Paint.ANTI_ALIAS_FLAG).apply { textSize = 30f; color = Color.BLACK }
        val all = "$date\n$title\n\n$text"
        val layout = StaticLayout.Builder.obtain(all, 0, all.length, paint, 880)
            .setAlignment(Layout.Alignment.ALIGN_NORMAL).build()
        var line = 0
        while (line < layout.lineCount) {
            val top = layout.getLineTop(line)
            var end = line
            while (end < layout.lineCount && layout.getLineBottom(end) - top <= 1290) end++
            if (end == line) end++
            val page = pdf.startPage(info())
            page.canvas.translate(60f, 60f - top)
            page.canvas.clipRect(0, top, 880, layout.getLineBottom(end - 1))
            layout.draw(page.canvas)
            pdf.finishPage(page)
            line = end
        }
    }
    pdf.writeTo(out)
    pdf.close()
}
