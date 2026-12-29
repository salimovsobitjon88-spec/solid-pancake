package uz.multfilm3d;

import android.app.*;
import android.content.Context;
import android.content.Intent;
import android.content.pm.ServiceInfo;
import android.media.MediaRecorder;
import android.media.projection.MediaProjection;
import android.media.projection.MediaProjectionManager;
import android.os.Build;
import android.os.IBinder;
import com.pedro.common.ConnectChecker;
import com.pedro.encoder.input.sources.audio.AudioSource;
import com.pedro.encoder.input.sources.audio.InternalAudioSource;
import com.pedro.encoder.input.sources.audio.MicrophoneSource;
import com.pedro.encoder.input.sources.audio.MixAudioSource;
import com.pedro.encoder.input.sources.audio.NoAudioSource;
import com.pedro.encoder.input.sources.video.NoVideoSource;
import com.pedro.encoder.input.sources.video.ScreenSource;
import com.pedro.library.generic.GenericStream;

/** Telefon ekranini (va ovozni) RTMP orqali jonli efirga uzatadigan fon xizmati. */
public class Efir extends Service implements ConnectChecker {
    static Tarmoq tinglovchi; static volatile boolean ishlayapti;
    static final String KANAL = "efir"; static final int ID = 7;
    GenericStream oqim; MediaProjection proyeksiya;

    static void xabar(String holat, String matn) { Tarmoq t = tinglovchi; if (t != null) t.js("_efir", holat, matn); }

    @Override public IBinder onBind(Intent i) { return null; }

    @Override public int onStartCommand(Intent i, int f, int id) {
        if (i == null || i.getParcelableExtra("data") == null) { stopSelf(); return START_NOT_STICKY; }
        String ovoz = i.getStringExtra("ovoz"); if (ovoz == null) ovoz = "mik";
        boolean mik = ovoz.equals("mik") || ovoz.equals("ikkala");
        NotificationManager nm = (NotificationManager) getSystemService(Context.NOTIFICATION_SERVICE);
        if (Build.VERSION.SDK_INT >= 26) nm.createNotificationChannel(new NotificationChannel(KANAL, "Jonli efir", NotificationManager.IMPORTANCE_LOW));
        PendingIntent och = PendingIntent.getActivity(this, 0, new Intent(this, Asosiy.class).addFlags(Intent.FLAG_ACTIVITY_SINGLE_TOP), PendingIntent.FLAG_IMMUTABLE);
        Notification.Builder b = Build.VERSION.SDK_INT >= 26 ? new Notification.Builder(this, KANAL) : new Notification.Builder(this);
        Notification n = b.setSmallIcon(android.R.drawable.presence_video_online).setContentTitle("Multfilm 3D: jonli efir").setContentText("Ekran efirga uzatilmoqda. To'xtatish uchun ilovani oching").setContentIntent(och).setOngoing(true).build();
        try {
            if (Build.VERSION.SDK_INT >= 29) startForeground(ID, n, ServiceInfo.FOREGROUND_SERVICE_TYPE_MEDIA_PROJECTION | (mik ? ServiceInfo.FOREGROUND_SERVICE_TYPE_MICROPHONE : 0));
            else startForeground(ID, n);
        } catch (Exception e) { xabar("xato", "Efir xizmati ishga tushmadi: " + e.getMessage()); stopSelf(); return START_NOT_STICKY; }

        try {
            MediaProjectionManager m = (MediaProjectionManager) getSystemService(Context.MEDIA_PROJECTION_SERVICE);
            proyeksiya = m.getMediaProjection(i.getIntExtra("kod", 0), i.getParcelableExtra("data"));
            if (proyeksiya == null) throw new IllegalStateException("ekranga ruxsat berilmadi");
            proyeksiya.registerCallback(new MediaProjection.Callback() { @Override public void onStop() { xabar("toxtadi", "Ekranni ulashish to'xtatildi"); stopSelf(); } }, null);
            boolean vertikal = i.getBooleanExtra("vertikal", true); int sifat = i.getIntExtra("sifat", 720);
            int w = sifat >= 1080 ? 1920 : 1280, h = sifat >= 1080 ? 1080 : 720, bitrate = sifat >= 1080 ? 4_500_000 : 2_500_000;
            AudioSource audio = ovoz.equals("yoq") ? new NoAudioSource()
                : ovoz.equals("ichki") && Build.VERSION.SDK_INT >= 29 ? new InternalAudioSource(proyeksiya, null)
                : ovoz.equals("ikkala") && Build.VERSION.SDK_INT >= 29 ? new MixAudioSource(proyeksiya, null, MediaRecorder.AudioSource.DEFAULT)
                : new MicrophoneSource(MediaRecorder.AudioSource.DEFAULT);
            oqim = new GenericStream(getApplicationContext(), this, new NoVideoSource(), audio);
            oqim.getGlInterface().setForceRender(true, 30);
            boolean tayyor = oqim.prepareVideo(w, h, bitrate, 30, 2, vertikal ? 90 : 0) && oqim.prepareAudio(44100, true, 128_000, mik, mik);
            if (!tayyor) throw new IllegalStateException("telefon bu sifatni qo'llamaydi, 720p ni tanlang");
            oqim.changeVideoSource(new ScreenSource(getApplicationContext(), proyeksiya));
            oqim.startStream(i.getStringExtra("url"));
            ishlayapti = true; xabar("ulanmoqda", "Efir serveriga ulanmoqda...");
        } catch (Exception e) { xabar("xato", "Efir boshlanmadi: " + e.getMessage()); stopSelf(); }
        return START_NOT_STICKY;
    }

    @Override public void onDestroy() {
        ishlayapti = false;
        try { if (oqim != null) { if (oqim.isStreaming()) oqim.stopStream(); oqim.release(); } } catch (Exception e) { }
        try { if (proyeksiya != null) proyeksiya.stop(); } catch (Exception e) { }
        oqim = null; proyeksiya = null; xabar("toxtadi", "Efir to'xtadi");
        super.onDestroy();
    }

    @Override public void onConnectionStarted(String url) { }
    @Override public void onConnectionSuccess() { xabar("efirda", "Ekran efirga uzatilmoqda"); }
    @Override public void onConnectionFailed(String sabab) { xabar("xato", "Efir serveriga ulanib bo'lmadi: " + sabab); stopSelf(); }
    @Override public void onDisconnect() { }
    @Override public void onAuthError() { xabar("xato", "Efir kaliti noto'g'ri"); stopSelf(); }
    @Override public void onAuthSuccess() { }
}
