package uz.multfilm3d;

import android.app.Activity;
import android.content.ContentValues;
import android.content.Intent;
import android.database.Cursor;
import android.net.Uri;
import android.os.Build;
import android.os.Environment;
import android.provider.MediaStore;
import android.provider.OpenableColumns;
import android.webkit.JavascriptInterface;
import android.webkit.WebView;
import org.json.JSONObject;
import java.io.*;
import java.net.*;
import java.nio.charset.StandardCharsets;
import java.util.Iterator;
import java.util.List;
import java.util.Map;

/**
 * YouTube, Instagram va TikTok'ga yuklash uchun telefon tomoni (JS nomi: TarmoqDroid).
 * Tarmoq so'rovlari shu yerda bajariladi: brauzer CORS cheklovi yo'q, katta video xotiraga yuklanmaydi.
 * Natijalar JS'ga window.Tarmoq._j(id, javob) orqali qaytadi.
 */
public class Tarmoq {
    static final int TANLASH = 5;
    final Activity a; final WebView w;
    ServerSocket server;

    Tarmoq(Activity a, WebView w) { this.a = a; this.w = w; }

    void js(String f, Object... args) {
        StringBuilder s = new StringBuilder("window.Tarmoq&&Tarmoq.").append(f).append("(");
        for (int i = 0; i < args.length; i++) { if (i > 0) s.append(','); Object x = args[i]; s.append(x instanceof Number ? x.toString() : JSONObject.quote(String.valueOf(x))); }
        String k = s.append(")").toString();
        a.runOnUiThread(() -> w.evaluateJavascript(k, null));
    }
    File chiqish() { File d = new File(a.getFilesDir(), "chiqish"); d.mkdirs(); return d; }

    // ---- Video manbasi: "fayl:NOM" (ilova ichidagi chiqish papkasi) yoki "uri:content://..." (galereyadan tanlangan) ----
    InputStream och(String m) throws IOException {
        if (m.startsWith("fayl:")) return new FileInputStream(fayl(m));
        if (m.startsWith("uri:")) { InputStream i = a.getContentResolver().openInputStream(Uri.parse(m.substring(4))); if (i == null) throw new IOException("Fayl ochilmadi"); return i; }
        throw new IOException("Video manbasi noto'g'ri");
    }
    File fayl(String m) throws IOException {
        String n = new File(m.substring(5)).getName(); File f = new File(chiqish(), n);
        if (!f.isFile()) throw new IOException("Video topilmadi, qayta chiqaring"); return f;
    }
    @JavascriptInterface public long hajm(String m) {
        try {
            if (m.startsWith("fayl:")) return fayl(m).length();
            if (m.startsWith("uri:")) try (Cursor c = a.getContentResolver().query(Uri.parse(m.substring(4)), new String[]{OpenableColumns.SIZE}, null, null, null)) { if (c != null && c.moveToFirst() && !c.isNull(0)) return c.getLong(0); }
        } catch (Exception e) { }
        return -1;
    }
    // ---- Brauzerdagi videoni (blob) chiqish papkasiga bo'laklab yozish ----
    RandomAccessFile yozuv;
    @JavascriptInterface public synchronized boolean yozBosh(String nom) { try { yozOxir(); File f = new File(chiqish(), new File(nom).getName()); f.delete(); yozuv = new RandomAccessFile(f, "rw"); return true; } catch (Exception e) { return false; } }
    @JavascriptInterface public synchronized boolean yoz(double p, String b64) { try { byte[] d = android.util.Base64.decode(b64, android.util.Base64.DEFAULT); yozuv.seek((long) p); yozuv.write(d); return true; } catch (Exception e) { return false; } }
    @JavascriptInterface public synchronized void yozOxir() { try { if (yozuv != null) yozuv.close(); } catch (Exception e) { } yozuv = null; }

    @JavascriptInterface public void tanla() {
        Intent i = new Intent(Intent.ACTION_OPEN_DOCUMENT); i.addCategory(Intent.CATEGORY_OPENABLE); i.setType("video/*");
        a.runOnUiThread(() -> { try { a.startActivityForResult(i, TANLASH); } catch (Exception e) { js("_tanlandi", "", "", -1); } });
    }
    void tanlandi(int natija, Intent d) {
        if (natija != Activity.RESULT_OK || d == null || d.getData() == null) { js("_tanlandi", "", "", -1); return; }
        Uri u = d.getData(); String nom = "video.mp4";
        try (Cursor c = a.getContentResolver().query(u, new String[]{OpenableColumns.DISPLAY_NAME}, null, null, null)) { if (c != null && c.moveToFirst() && !c.isNull(0)) nom = c.getString(0); } catch (Exception e) { }
        String m = "uri:" + u; js("_tanlandi", m, nom, hajm(m));
    }

    // ---- HTTP: oddiy so'rov (matn tanasi) ----
    @JavascriptInterface public void http(String id, String usul, String url, String sarlavha, String tana) {
        new Thread(() -> {
            HttpURLConnection c = null;
            try {
                c = ulan(usul, url, sarlavha);
                if (tana != null && (!tana.isEmpty() || "PUT".equals(usul) || "POST".equals(usul))) { byte[] b = tana.getBytes(StandardCharsets.UTF_8); c.setDoOutput(true); c.setFixedLengthStreamingMode(b.length); try (OutputStream o = c.getOutputStream()) { o.write(b); } }
                js("_j", id, javob(c));
            } catch (Exception e) { js("_j", id, xato(e)); }
            finally { if (c != null) c.disconnect(); }
        }).start();
    }

    // ---- HTTP: faylni chiqish papkasiga yuklab olish (Avto video natijasi) ----
    @JavascriptInterface public void olib(String id, String url, String nom) {
        new Thread(() -> {
            HttpURLConnection c = null; File t = new File(chiqish(), new File(nom).getName()), v = new File(chiqish(), t.getName() + ".qism");
            try {
                c = ulan("GET", url, "{}"); int k = c.getResponseCode(); if (k != 200) throw new IOException("Server javobi: " + k);
                long jami = c.getContentLengthLong(), n = 0, oxirgi = 0; int b;
                try (InputStream i = c.getInputStream(); OutputStream o = new FileOutputStream(v)) {
                    byte[] buf = new byte[1 << 16];
                    while ((b = i.read(buf)) > 0) { o.write(buf, 0, b); n += b; if (n - oxirgi > 512 * 1024) { oxirgi = n; js("_jarayon", id, (double) n); } }
                }
                if (jami > 0 && n != jami) throw new IOException("Yuklab olish uzilib qoldi");
                t.delete(); if (!v.renameTo(t)) throw new IOException("Fayl saqlanmadi");
                js("_j", id, new JSONObject().put("s", 200).put("b", "").toString());
            } catch (Exception e) { v.delete(); js("_j", id, xato(e)); }
            finally { if (c != null) c.disconnect(); }
        }).start();
    }

    // ---- HTTP: videoning bir bo'lagini (yoki hammasini) tana qilib yuborish ----
    @JavascriptInterface public void yukla(String id, String usul, String url, String sarlavha, String manba, double boshi, double uzunlik) {
        new Thread(() -> {
            HttpURLConnection c = null;
            try (InputStream i = och(manba)) {
                long b0 = (long) boshi, n = (long) uzunlik; otkaz(i, b0);
                c = ulan(usul, url, sarlavha); c.setDoOutput(true); c.setFixedLengthStreamingMode(n);
                try (OutputStream o = c.getOutputStream()) {
                    byte[] buf = new byte[1 << 16]; long qoldi = n, oxirgi = 0, yuborildi = 0; int k;
                    while (qoldi > 0 && (k = i.read(buf, 0, (int) Math.min(buf.length, qoldi))) > 0) {
                        o.write(buf, 0, k); qoldi -= k; yuborildi += k;
                        if (yuborildi - oxirgi > 512 * 1024) { oxirgi = yuborildi; js("_jarayon", id, (double) yuborildi); }
                    }
                    if (qoldi > 0) throw new IOException("Fayl kutilganidan qisqa");
                }
                js("_jarayon", id, (double) n);
                js("_j", id, javob(c));
            } catch (Exception e) { js("_j", id, xato(e)); }
            finally { if (c != null) c.disconnect(); }
        }).start();
    }

    // ---- HTTP: multipart/form-data, video bitta maydonda (vaqtinchalik havola xizmati uchun) ----
    @JavascriptInterface public void forma(String id, String url, String maydonlar, String faylMaydoni, String faylNomi, String manba) {
        new Thread(() -> {
            HttpURLConnection c = null;
            try (InputStream i = och(manba)) {
                long n = hajm(manba); if (n <= 0) throw new IOException("Video hajmi aniqlanmadi");
                String ch = "----Multfilm3D" + System.nanoTime();
                ByteArrayOutputStream bosh = new ByteArrayOutputStream(); JSONObject f = new JSONObject(maydonlar);
                for (Iterator<String> it = f.keys(); it.hasNext(); ) { String k = it.next(); bosh.write(("--" + ch + "\r\nContent-Disposition: form-data; name=\"" + k + "\"\r\n\r\n" + f.getString(k) + "\r\n").getBytes(StandardCharsets.UTF_8)); }
                bosh.write(("--" + ch + "\r\nContent-Disposition: form-data; name=\"" + faylMaydoni + "\"; filename=\"" + faylNomi.replaceAll("[\"\\r\\n]", "_") + "\"\r\nContent-Type: video/mp4\r\n\r\n").getBytes(StandardCharsets.UTF_8));
                byte[] oxir = ("\r\n--" + ch + "--\r\n").getBytes(StandardCharsets.UTF_8), b = bosh.toByteArray();
                c = ulan("POST", url, "{\"Content-Type\":\"multipart/form-data; boundary=" + ch + "\"}"); c.setDoOutput(true); c.setFixedLengthStreamingMode(b.length + n + oxir.length);
                try (OutputStream o = c.getOutputStream()) {
                    o.write(b); byte[] buf = new byte[1 << 16]; long yuborildi = 0, oxirgi = 0; int k;
                    while ((k = i.read(buf)) > 0) { o.write(buf, 0, k); yuborildi += k; if (yuborildi - oxirgi > 512 * 1024) { oxirgi = yuborildi; js("_jarayon", id, (double) yuborildi); } }
                    o.write(oxir);
                }
                js("_j", id, javob(c));
            } catch (Exception e) { js("_j", id, xato(e)); }
            finally { if (c != null) c.disconnect(); }
        }).start();
    }

    static void otkaz(InputStream i, long n) throws IOException { while (n > 0) { long s = i.skip(n); if (s <= 0) { if (i.read() < 0) throw new IOException("Fayl kutilganidan qisqa"); s = 1; } n -= s; } }
    static HttpURLConnection ulan(String usul, String url, String sarlavha) throws Exception {
        URL u = new URL(url); if (!"https".equals(u.getProtocol())) throw new IOException("Faqat https manzillar");
        HttpURLConnection c = (HttpURLConnection) u.openConnection(); c.setRequestMethod(usul); c.setConnectTimeout(30000); c.setReadTimeout(180000); c.setInstanceFollowRedirects(true);
        if (sarlavha != null && !sarlavha.isEmpty()) { JSONObject h = new JSONObject(sarlavha); for (Iterator<String> it = h.keys(); it.hasNext(); ) { String k = it.next(); c.setRequestProperty(k, h.getString(k)); } }
        return c;
    }
    static String javob(HttpURLConnection c) throws Exception {
        int s = c.getResponseCode(); InputStream i = s >= 400 ? c.getErrorStream() : c.getInputStream(); String b = "";
        if (i != null) try (InputStream x = i) { ByteArrayOutputStream o = new ByteArrayOutputStream(); byte[] buf = new byte[8192]; int k; while ((k = x.read(buf)) > 0 && o.size() < 2_000_000) o.write(buf, 0, k); b = o.toString("UTF-8"); }
        JSONObject h = new JSONObject();
        for (Map.Entry<String, List<String>> e : c.getHeaderFields().entrySet()) if (e.getKey() != null && !e.getValue().isEmpty()) h.put(e.getKey().toLowerCase(), e.getValue().get(0));
        return new JSONObject().put("s", s).put("b", b).put("h", h).toString();
    }
    static String xato(Exception e) { try { return new JSONObject().put("s", 0).put("b", "").put("x", e.getMessage() == null ? e.toString() : e.getMessage()).toString(); } catch (Exception z) { return "{\"s\":0}"; } }

    // ---- TikTok kirish: brauzer http://127.0.0.1:PORT/... ga qaytaradi, shu yerda ushlaymiz ----
    @JavascriptInterface public synchronized boolean tingla(int port) {
        toxta();
        try { server = new ServerSocket(port, 1, InetAddress.getByName("127.0.0.1")); server.setSoTimeout(15 * 60 * 1000); }
        catch (Exception e) { return false; }
        final ServerSocket s = server;
        new Thread(() -> {
            try {
                while (!s.isClosed()) {
                    try (Socket k = s.accept()) {
                        k.setSoTimeout(10000);
                        BufferedReader r = new BufferedReader(new InputStreamReader(k.getInputStream(), StandardCharsets.UTF_8));
                        String q = r.readLine(); if (q == null) continue; String[] p = q.split(" ");
                        String yol = p.length > 1 ? p[1] : "/";
                        boolean bizniki = yol.contains("code=") || yol.contains("error=");
                        String html = "<!doctype html><meta charset=utf-8><meta name=viewport content='width=device-width'><body style='font:18px sans-serif;background:#1d1d1d;color:#eee;padding:24px'>"
                            + (bizniki ? "<h2>Tayyor</h2><p>Endi Multfilm 3D ilovasiga qayting.</p>" : "<p>Kutilmoqda...</p>") + "</body>";
                        byte[] b = html.getBytes(StandardCharsets.UTF_8);
                        OutputStream o = k.getOutputStream(); o.write(("HTTP/1.1 200 OK\r\nContent-Type: text/html; charset=utf-8\r\nContent-Length: " + b.length + "\r\nConnection: close\r\n\r\n").getBytes(StandardCharsets.UTF_8)); o.write(b); o.flush();
                        if (bizniki) { js("_qaytdi", "http://127.0.0.1:" + port + yol); break; }
                    } catch (SocketTimeoutException e) { break; }
                }
            } catch (Exception e) { }
            try { s.close(); } catch (Exception e) { }
        }).start();
        return true;
    }
    @JavascriptInterface public synchronized void toxta() { try { if (server != null) server.close(); } catch (Exception e) { } server = null; }

    // Nusxalangan matn (Instagram kalitini qo'yish tugmasi uchun), asosiy oqimda o'qiladi
    @JavascriptInterface public String bufer() {
        java.util.concurrent.FutureTask<String> f = new java.util.concurrent.FutureTask<>(() -> {
            android.content.ClipboardManager m = (android.content.ClipboardManager) a.getSystemService(android.content.Context.CLIPBOARD_SERVICE);
            android.content.ClipData d = m == null ? null : m.getPrimaryClip(); if (d == null || d.getItemCount() == 0) return "";
            CharSequence t = d.getItemAt(0).coerceToText(a); return t == null ? "" : t.toString();
        });
        a.runOnUiThread(f); try { return f.get(3, java.util.concurrent.TimeUnit.SECONDS); } catch (Exception e) { return ""; }
    }

    @JavascriptInterface public void brauzer(String url) {
        Uri u = Uri.parse(url); if (!"https".equals(u.getScheme())) return;
        a.runOnUiThread(() -> { try { a.startActivity(new Intent(Intent.ACTION_VIEW, u)); } catch (Exception e) { } });
    }

    // ---- Jonli efir: ekran ruxsati, keyin Efir xizmati ----
    static final int EFIR = 6; Intent efirSozlama; boolean bildirishSoraldi;
    @JavascriptInterface public String efirBoshla(String url, String ovoz, boolean vertikal, int sifat) {
        if (!url.startsWith("rtmp://") && !url.startsWith("rtmps://")) return "Efir manzili rtmp:// bilan boshlanishi kerak";
        boolean mik = ovoz.equals("mik") || ovoz.equals("ikkala");
        java.util.ArrayList<String> kerak = new java.util.ArrayList<>();
        if (mik && a.checkSelfPermission(android.Manifest.permission.RECORD_AUDIO) != android.content.pm.PackageManager.PERMISSION_GRANTED) kerak.add(android.Manifest.permission.RECORD_AUDIO);
        if (Build.VERSION.SDK_INT >= 33 && !bildirishSoraldi && a.checkSelfPermission(android.Manifest.permission.POST_NOTIFICATIONS) != android.content.pm.PackageManager.PERMISSION_GRANTED) { kerak.add(android.Manifest.permission.POST_NOTIFICATIONS); bildirishSoraldi = true; }
        if (!kerak.isEmpty()) { a.runOnUiThread(() -> a.requestPermissions(kerak.toArray(new String[0]), 7)); return "ruxsat"; }
        Efir.tinglovchi = this;
        efirSozlama = new Intent(a, Efir.class).putExtra("url", url).putExtra("ovoz", ovoz).putExtra("vertikal", vertikal).putExtra("sifat", sifat);
        android.media.projection.MediaProjectionManager m = (android.media.projection.MediaProjectionManager) a.getSystemService(android.content.Context.MEDIA_PROJECTION_SERVICE);
        a.runOnUiThread(() -> { try { a.startActivityForResult(m.createScreenCaptureIntent(), EFIR); } catch (Exception e) { js("_efir", "xato", "Ekran ruxsati oynasi ochilmadi"); } });
        return "";
    }
    void efirRuxsat(int natija, Intent d) {
        if (natija != Activity.RESULT_OK || d == null || efirSozlama == null) { js("_efir", "toxtadi", "Ekranni ulashishga ruxsat berilmadi"); return; }
        Intent i = efirSozlama.putExtra("kod", natija).putExtra("data", d);
        try { if (Build.VERSION.SDK_INT >= 26) a.startForegroundService(i); else a.startService(i); } catch (Exception e) { js("_efir", "xato", "Efir boshlanmadi: " + e.getMessage()); }
    }
    @JavascriptInterface public void efirToxtat() { a.runOnUiThread(() -> a.stopService(new Intent(a, Efir.class))); }
    @JavascriptInterface public boolean efirdami() { return Efir.ishlayapti; }

    // ---- Zaxira yo'l: videoni platforma ilovasining o'ziga ulashish ----
    @JavascriptInterface public void ulash(String manba, String paketlar) {
        new Thread(() -> {
            try {
                Uri u = manba.startsWith("uri:") ? Uri.parse(manba.substring(4)) : galereyaga(fayl(manba));
                a.runOnUiThread(() -> {
                    for (String p : paketlar.split(",")) {
                        if (p.isEmpty()) continue;
                        Intent i = new Intent(Intent.ACTION_SEND).setType("video/mp4").putExtra(Intent.EXTRA_STREAM, u).addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION).setPackage(p);
                        try { a.startActivity(i); return; } catch (Exception e) { }
                    }
                    Intent i = new Intent(Intent.ACTION_SEND).setType("video/mp4").putExtra(Intent.EXTRA_STREAM, u).addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);
                    try { a.startActivity(Intent.createChooser(i, "Ulashish")); } catch (Exception e) { }
                });
            } catch (Exception e) { js("_xabar", "Ulashib bo'lmadi: " + e.getMessage()); }
        }).start();
    }
    Uri galereyaga(File f) throws Exception {
        if (Build.VERSION.SDK_INT < 29) {
            File d = new File(Environment.getExternalStoragePublicDirectory(Environment.DIRECTORY_MOVIES), "Multfilm3D"); d.mkdirs(); File y = new File(d, f.getName());
            if (!y.exists()) try (InputStream i = new FileInputStream(f); OutputStream o = new FileOutputStream(y)) { byte[] b = new byte[1 << 20]; int n; while ((n = i.read(b)) > 0) o.write(b, 0, n); }
            ContentValues v = new ContentValues(); v.put(MediaStore.MediaColumns.DATA, y.getAbsolutePath()); v.put(MediaStore.MediaColumns.DISPLAY_NAME, y.getName()); v.put(MediaStore.MediaColumns.MIME_TYPE, "video/mp4");
            Uri u = a.getContentResolver().insert(MediaStore.Video.Media.EXTERNAL_CONTENT_URI, v); if (u == null) throw new IOException("Galereyaga yozilmadi"); return u;
        }
        ContentValues c = new ContentValues(); c.put(MediaStore.MediaColumns.DISPLAY_NAME, f.getName()); c.put(MediaStore.MediaColumns.MIME_TYPE, "video/mp4"); c.put(MediaStore.MediaColumns.RELATIVE_PATH, Environment.DIRECTORY_MOVIES + "/Multfilm3D"); c.put(MediaStore.MediaColumns.IS_PENDING, 1);
        Uri u = a.getContentResolver().insert(MediaStore.Video.Media.EXTERNAL_CONTENT_URI, c);
        try (InputStream i = new FileInputStream(f); OutputStream o = a.getContentResolver().openOutputStream(u)) { byte[] b = new byte[1 << 20]; int n; while ((n = i.read(b)) > 0) o.write(b, 0, n); }
        c.clear(); c.put(MediaStore.MediaColumns.IS_PENDING, 0); a.getContentResolver().update(u, c, null, null); return u;
    }
}
