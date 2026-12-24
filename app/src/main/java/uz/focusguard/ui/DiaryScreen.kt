package uz.focusguard.ui

import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.gestures.awaitEachGesture
import androidx.compose.foundation.gestures.awaitFirstDown
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clipToBounds
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.*
import androidx.compose.ui.graphics.drawscope.DrawScope
import androidx.compose.ui.graphics.drawscope.scale
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.lifecycle.viewmodel.compose.viewModel
import uz.focusguard.FocusApp
import uz.focusguard.diary.*
import uz.focusguard.vm.DiaryViewModel
import java.time.LocalDate
import androidx.compose.ui.graphics.drawscope.Stroke as LineStyle

private fun DrawScope.ink(s: Stroke) {
    if (s.points.isEmpty()) return
    val path = Path().apply {
        moveTo(s.points[0].first, s.points[0].second)
        lineTo(s.points[0].first + 0.1f, s.points[0].second)
        s.points.drop(1).forEach { lineTo(it.first, it.second) }
    }
    drawPath(
        path, Color(s.color),
        style = LineStyle(width = s.width, cap = StrokeCap.Round, join = StrokeJoin.Round),
        blendMode = if (s.eraser) BlendMode.Clear else BlendMode.SrcOver
    )
}

@Composable
private fun DrawingPage(
    strokes: List<Stroke>, grid: Boolean, color: Int, width: Float, eraser: Boolean,
    onStroke: (Stroke) -> Unit, modifier: Modifier
) {
    var current by remember { mutableStateOf<Stroke?>(null) }
    Box(modifier, contentAlignment = Alignment.TopCenter) {
        Box(Modifier.aspectRatio(PAGE_W / PAGE_H).background(Color.White).border(1.dp, Color.Gray).clipToBounds()) {
            Canvas(Modifier.fillMaxSize()) {
                scale(size.width / PAGE_W, pivot = Offset.Zero) {
                    val line = Color(0xFFBED2EB)
                    var y = 70f
                    while (y < PAGE_H) { drawLine(line, Offset(0f, y), Offset(PAGE_W, y), 1.5f); y += 55f }
                    if (grid) { var x = 55f; while (x < PAGE_W) { drawLine(line, Offset(x, 0f), Offset(x, PAGE_H), 1.5f); x += 55f } }
                }
            }
            Canvas(
                Modifier.fillMaxSize()
                    .graphicsLayer(compositingStrategy = CompositingStrategy.Offscreen)
                    .pointerInput(color, width, eraser) {
                        awaitEachGesture {
                            val down = awaitFirstDown()
                            val k = PAGE_W / size.width
                            fun point(o: Offset) = o.x * k to o.y * k
                            val w = if (eraser) width * 5 else width
                            var s = Stroke(color, w, eraser, listOf(point(down.position)))
                            current = s
                            down.consume()
                            while (true) {
                                val event = awaitPointerEvent()
                                val change = event.changes.firstOrNull { it.id == down.id } ?: break
                                if (!change.pressed) break
                                s = s.copy(points = s.points + point(change.position))
                                current = s
                                change.consume()
                            }
                            onStroke(s)
                            current = null
                        }
                    }
            ) {
                scale(size.width / PAGE_W, pivot = Offset.Zero) {
                    strokes.forEach { ink(it) }
                    current?.let { ink(it) }
                }
            }
        }
    }
}

@Composable
fun DiaryScreen(vm: DiaryViewModel = viewModel()) {
    val app = LocalContext.current.applicationContext as FocusApp
    val entries by vm.entries.collectAsStateWithLifecycle()
    var date by remember { mutableStateOf(LocalDate.now()) }
    var title by remember { mutableStateOf("") }
    var text by remember { mutableStateOf("") }
    var strokes by remember { mutableStateOf(listOf<Stroke>()) }
    var grid by remember { mutableStateOf(false) }
    var dirty by remember { mutableStateOf(false) }
    var loaded by remember { mutableStateOf(false) }
    var mode by remember { mutableIntStateOf(0) }
    var color by remember { mutableIntStateOf(android.graphics.Color.BLACK) }
    var width by remember { mutableFloatStateOf(5f) }
    var eraser by remember { mutableStateOf(false) }
    var picking by remember { mutableStateOf(false) }
    var archive by remember { mutableStateOf(false) }

    fun save() {
        if (loaded && dirty) { vm.save(date.toString(), title, text, strokes, grid); dirty = false }
    }
    fun open(d: LocalDate) { save(); loaded = false; date = d }

    LaunchedEffect(date) {
        val e = vm.load(date.toString())
        title = e?.title.orEmpty()
        text = e?.text.orEmpty()
        strokes = e?.let { decode(it.strokes) } ?: emptyList()
        grid = e?.grid ?: false
        dirty = false
        loaded = true
    }
    // Bo'limdan chiqilganda avtomatik saqlanadi.
    DisposableEffect(Unit) { onDispose { save() } }

    val png = rememberLauncherForActivityResult(ActivityResultContracts.CreateDocument("image/png")) { uri ->
        if (uri != null) vm.export(uri, false, date.toString(), title, text, strokes, grid)
    }
    val pdf = rememberLauncherForActivityResult(ActivityResultContracts.CreateDocument("application/pdf")) { uri ->
        if (uri != null) vm.export(uri, true, date.toString(), title, text, strokes, grid)
    }

    Column(Modifier.fillMaxSize().padding(horizontal = 12.dp), verticalArrangement = Arrangement.spacedBy(4.dp)) {
        Row(Modifier.horizontalScroll(rememberScrollState()), horizontalArrangement = Arrangement.spacedBy(6.dp)) {
            OutlinedButton(onClick = { picking = true }) { Text(shortDate(toMillis(date))) }
            OutlinedButton(onClick = { save(); archive = true }) { Text("Arxiv") }
            Button(onClick = { vm.save(date.toString(), title, text, strokes, grid); dirty = false }) { Text("Saqlash") }
            OutlinedButton(onClick = { app.skipLockOnce = true; png.launch("daftar-$date.png") }) { Text("PNG") }
            OutlinedButton(onClick = { app.skipLockOnce = true; pdf.launch("daftar-$date.pdf") }) { Text("PDF") }
        }
        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            FilterChip(mode == 0, { mode = 0 }, { Text("Qo'lda") })
            FilterChip(mode == 1, { mode = 1 }, { Text("Klaviatura") })
        }
        MoodRow(date.toString())
        if (mode == 0) {
            Row(Modifier.horizontalScroll(rememberScrollState()), verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                FilterChip(!eraser, { eraser = false }, { Text("Qalam") })
                FilterChip(eraser, { eraser = true }, { Text("O'chirgich") })
                listOf(0xFF000000, 0xFF1565C0, 0xFFC62828, 0xFF2E7D32, 0xFFEF6C00, 0xFF6A1B9A).forEach { c ->
                    val argb = c.toInt()
                    Box(
                        Modifier.size(30.dp).background(Color(argb), CircleShape)
                            .border(if (color == argb && !eraser) 3.dp else 0.dp, MaterialTheme.colorScheme.primary, CircleShape)
                            .clickable { color = argb; eraser = false }
                    )
                }
                TextButton(onClick = { strokes = strokes.dropLast(1); dirty = true }) { Text("Ortga") }
                TextButton(onClick = { strokes = emptyList(); dirty = true }) { Text("Tozalash") }
                FilterChip(grid, { grid = !grid; dirty = true }, { Text("Katak") })
            }
            Slider(width, { width = it }, valueRange = 2f..20f)
            DrawingPage(strokes, grid, color, width, eraser, { strokes = strokes + it; dirty = true }, Modifier.fillMaxWidth().weight(1f))
        } else {
            Column(Modifier.fillMaxSize().verticalScroll(rememberScrollState()), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                OutlinedTextField(title, { title = it; dirty = true }, label = { Text("Sarlavha") }, modifier = Modifier.fillMaxWidth())
                OutlinedTextField(text, { text = it; dirty = true }, label = { Text("Bugun nimalar bo'ldi?") }, minLines = 12, modifier = Modifier.fillMaxWidth())
            }
        }
    }

    if (picking) PickDate(date, { picking = false }) { if (it != date) open(it) }
    if (archive) AlertDialog(
        onDismissRequest = { archive = false },
        title = { Text("Eski yozuvlar") },
        text = {
            LazyColumn {
                if (entries.isEmpty()) item { Text("Hali yozuv yo'q") }
                items(entries, key = { it.date }) { e ->
                    ListItem(
                        headlineContent = { Text(e.date) },
                        supportingContent = { Text(e.title.ifBlank { e.text }.take(40)) },
                        modifier = Modifier.clickable { archive = false; if (e.date != date.toString()) open(LocalDate.parse(e.date)) }
                    )
                }
            }
        },
        confirmButton = { TextButton(onClick = { archive = false }) { Text("Yopish") } }
    )
}
