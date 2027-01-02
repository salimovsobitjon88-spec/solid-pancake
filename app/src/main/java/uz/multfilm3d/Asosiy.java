package uz.multfilm3d;

import android.Manifest;
import android.app.Activity;
import android.content.*;
import android.content.pm.PackageManager;
import android.net.Uri;
import android.os.*;
import android.provider.MediaStore;
import android.util.Base64;
import android.view.*;
import android.webkit.*;
import androidx.webkit.WebViewAssetLoader;
import java.io.*;
import java.util.ArrayList;

public class Asosiy extends Activity {
    WebView w; ValueCallback<Uri[]> tanlov; PermissionRequest ruxsat; Uri oxirgi; String oxirgiTur;
    RandomAccessFile f; File fayl; String nom, tur; Tarmoq tarmoq;

    @Override protected void onCreate(Bundle b) {
        super.onCreate(b);
        w = new WebView(this); setContentView(w);
        w.setBackgroundColor(0xFF15181F);
        w.setOnApplyWindowInsetsListener((v, i) -> {
            if (Build.VERSION.SDK_INT >= 30) { android.graphics.Insets s = i.getInsets(WindowInsets.Type.systemBars() | WindowInsets.Type.ime() | WindowInsets.Type.displayCutout()); v.setPadding(0, 0, 0, 0); ViewGroup.MarginLayoutParams p = (ViewGroup.MarginLayoutParams) v.getLayoutParams(); p.setMargins(s.left, s.top, s.right, s.bottom); v.setLayoutParams(p); return WindowInsets.CONSUMED; }
            return v.onApplyWindowInsets(i);
        });
        File d = chiqish(); File[] eski = d.listFiles(); if (eski != null) for (File x : eski) if (System.currentTimeMillis() - x.lastModified() > 86400000L) x.delete();
        final WebViewAssetLoader L = new WebViewAssetLoader.Builder().addPathHandler("/assets/", new WebViewAssetLoader.AssetsPathHandler(this)).addPathHandler("/chiqish/", new WebViewAssetLoader.InternalStoragePathHandler(this, d)).build();
        WebSettings s = w.getSettings(); s.setJavaScriptEnabled(true); s.setDomStorageEnabled(true); s.setMediaPlaybackRequiresUserGesture(false); s.setAllowFileAccess(false); s.setAllowContentAccess(false); s.setTextZoom(100);
        w.addJavascriptInterface(new Kopirik(), "Droid");
        tarmoq = new Tarmoq(this, w); w.addJavascriptInterface(tarmoq, "TarmoqDroid");
        w.setWebViewClient(new WebViewClient() {
            @Override public WebResourceResponse shouldInterceptRequest(WebView v, WebResourceRequest r) { return L.shouldInterceptRequest(r.getUrl()); }
            @Override public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest r) { tashqi(r.getUrl()); return true; }
            @Override public boolean onRenderProcessGone(WebView v, RenderProcessGoneDetail x) { recreate(); return true; }
        });
        w.setWebChromeClient(new WebChromeClient() {
            @Override public boolean onShowFileChooser(WebView v, ValueCallback<Uri[]> c, FileChooserParams p) {
                if (tanlov != null) tanlov.onReceiveValue(null); tanlov = c;
                Intent i = new Intent(Intent.ACTION_OPEN_DOCUMENT); i.addCategory(Intent.CATEGORY_OPENABLE); i.setType("*/*");
                ArrayList<String> t = new ArrayList<>(); for (String a : p.getAcceptTypes()) for (String q : a.split(",")) { q = q.trim(); if (q.contains("/")) t.add(q); }
                if (!t.isEmpty()) i.putExtra(Intent.EXTRA_MIME_TYPES, t.toArray(new String[0]));
                for (String q : p.getAcceptTypes()) if (q.contains(".glb") || q.contains("json")) i.removeExtra(Intent.EXTRA_MIME_TYPES);
                i.putExtra(Intent.EXTRA_ALLOW_MULTIPLE, p.getMode() == FileChooserParams.MODE_OPEN_MULTIPLE);
                try { startActivityForResult(i, 1); } catch (Exception e) { tanlov = null; return false; } return true;
            }
            @Override public void onPermissionRequest(PermissionRequest r) { runOnUiThread(() -> { boolean mik = false; for (String q : r.getResources()) if (PermissionRequest.RESOURCE_AUDIO_CAPTURE.equals(q)) mik = true; if (!mik || !"appassets.androidplatform.net".equals(r.getOrigin().getHost())) { r.deny(); return; } if (checkSelfPermission(Manifest.permission.RECORD_AUDIO) == PackageManager.PERMISSION_GRANTED) r.grant(new String[]{PermissionRequest.RESOURCE_AUDIO_CAPTURE}); else { ruxsat = r; requestPermissions(new String[]{Manifest.permission.RECORD_AUDIO}, 2); } }); }
        });
        if (Build.VERSION.SDK_INT <= 28 && checkSelfPermission(Manifest.permission.WRITE_EXTERNAL_STORAGE) != PackageManager.PERMISSION_GRANTED) requestPermissions(new String[]{Manifest.permission.WRITE_EXTERNAL_STORAGE}, 3);
        w.loadUrl("https://appassets.androidplatform.net/assets/index.html");
    }
    File chiqish() { File d = new File(getFilesDir(), "chiqish"); d.mkdirs(); return d; }
    void tashqi(Uri u) { String s = u.getScheme(); if ("https".equals(s)) try { startActivity(new Intent(Intent.ACTION_VIEW, u)); } catch (Exception e) { } }
    @Override public void onRequestPermissionsResult(int k, String[] p, int[] g) { if (k == 2 && ruxsat != null) { if (g.length > 0 && g[0] == PackageManager.PERMISSION_GRANTED) ruxsat.grant(new String[]{PermissionRequest.RESOURCE_AUDIO_CAPTURE}); else ruxsat.deny(); ruxsat = null; } }
    @Override protected void onDestroy() { if (tarmoq != null) tarmoq.toxta(); super.onDestroy(); }
    @Override protected void onActivityResult(int k, int r, Intent d) {
        if (k == Tarmoq.TANLASH) { tarmoq.tanlandi(r, d); return; }
        if (k == Tarmoq.EFIR) { tarmoq.efirRuxsat(r, d); return; }
        if (k != 1 || tanlov == null) return; Uri[] u = null;
        if (r == RESULT_OK && d != null) { ClipData c = d.getClipData(); if (c != null) { u = new Uri[c.getItemCount()]; for (int i = 0; i < u.length; i++) u[i] = c.getItemAt(i).getUri(); } else if (d.getData() != null) u = new Uri[]{d.getData()}; }
        tanlov.onReceiveValue(u); tanlov = null;
    }
    long oldingi; @Override public void onBackPressed() { w.evaluateJavascript("window.ortga?window.ortga():false", v -> { if ("true".equals(v)) return; if (System.currentTimeMillis() - oldingi < 2500) finish(); else { oldingi = System.currentTimeMillis(); android.widget.Toast.makeText(this, "Chiqish uchun yana bir marta bosiladi", android.widget.Toast.LENGTH_SHORT).show(); } }); }

    class Kopirik {
        @JavascriptInterface public synchronized boolean open(String n, String t) { try { yop(); nom = n.replaceAll("[^A-Za-z0-9._-]", "_"); tur = t; fayl = new File(chiqish(), nom); fayl.delete(); f = new RandomAccessFile(fayl, "rw"); return true; } catch (Exception e) { return false; } }
        @JavascriptInterface public synchronized boolean write(double p, String b) { try { byte[] d = Base64.decode(b, Base64.DEFAULT); f.seek((long) p); f.write(d); return true; } catch (Exception e) { return false; } }
        @JavascriptInterface public synchronized String close(boolean saqla) { yop(); if (fayl == null) return ""; if (!saqla) { fayl.delete(); return ""; } try { return galereya(); } catch (Exception e) { return "xato: " + e.getMessage(); } }
        @JavascriptInterface public void share() { if (oxirgi == null) return; Intent i = new Intent(Intent.ACTION_SEND); i.setType(oxirgiTur); i.putExtra(Intent.EXTRA_STREAM, oxirgi); i.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION); runOnUiThread(() -> startActivity(Intent.createChooser(i, "Ulashish"))); }
        // Chizish paytida butun ekran: telefonning yuqori va pastki chiziqlari yashiriladi
        @JavascriptInterface public void toliq(boolean y) { runOnUiThread(() -> {
            if (Build.VERSION.SDK_INT >= 30) { WindowInsetsController c = getWindow().getInsetsController(); if (c == null) return; if (y) { c.setSystemBarsBehavior(WindowInsetsController.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE); c.hide(WindowInsets.Type.systemBars()); } else c.show(WindowInsets.Type.systemBars()); }
            else getWindow().getDecorView().setSystemUiVisibility(y ? View.SYSTEM_UI_FLAG_FULLSCREEN | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION | View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY : 0);
        }); }
        @JavascriptInterface public void awake(boolean y) { runOnUiThread(() -> { if (y) getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON); else getWindow().clearFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON); }); }
        void yop() { try { if (f != null) f.close(); } catch (Exception e) { } f = null; }
    }
    String galereya() throws Exception {
        boolean v = tur.startsWith("video"), r = tur.startsWith("image"); String papka = v ? Environment.DIRECTORY_MOVIES : r ? Environment.DIRECTORY_PICTURES : Environment.DIRECTORY_DOWNLOADS;
        if (Build.VERSION.SDK_INT >= 29) {
            ContentValues c = new ContentValues(); c.put(MediaStore.MediaColumns.DISPLAY_NAME, nom); c.put(MediaStore.MediaColumns.MIME_TYPE, tur); c.put(MediaStore.MediaColumns.RELATIVE_PATH, papka + "/Multfilm3D"); c.put(MediaStore.MediaColumns.IS_PENDING, 1);
            Uri t = v ? MediaStore.Video.Media.EXTERNAL_CONTENT_URI : r ? MediaStore.Images.Media.EXTERNAL_CONTENT_URI : MediaStore.Downloads.EXTERNAL_CONTENT_URI, u = getContentResolver().insert(t, c);
            try (InputStream i = new FileInputStream(fayl); OutputStream o = getContentResolver().openOutputStream(u)) { byte[] b = new byte[1 << 20]; int n; while ((n = i.read(b)) > 0) o.write(b, 0, n); }
            c.clear(); c.put(MediaStore.MediaColumns.IS_PENDING, 0); getContentResolver().update(u, c, null, null); oxirgi = u; oxirgiTur = tur;
        } else { File d = new File(Environment.getExternalStoragePublicDirectory(papka), "Multfilm3D"); d.mkdirs(); File y = new File(d, nom); try (InputStream i = new FileInputStream(fayl); OutputStream o = new FileOutputStream(y)) { byte[] b = new byte[1 << 20]; int n; while ((n = i.read(b)) > 0) o.write(b, 0, n); } android.media.MediaScannerConnection.scanFile(this, new String[]{y.getPath()}, new String[]{tur}, (p, u) -> { oxirgi = u; oxirgiTur = tur; }); }
        return papka + "/Multfilm3D/" + nom;
    }
}
