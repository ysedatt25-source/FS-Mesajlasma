package com.fs.mesajlasma;

import android.app.*;
import android.content.*;
import android.media.AudioManager;
import android.os.*;
import android.util.Log;
import java.text.SimpleDateFormat;
import java.util.Date;
import java.util.Locale;

/** Device-local, bounded technical trace. Never store tokens, caller names, call IDs, or messages. */
final class AudioDiagnostics {
    private static final String PREF="fs-audio-diagnostics-v1";
    static synchronized void event(Context context, String status) {
        if(context==null)return;
        try{
            String stamp=new SimpleDateFormat("HH:mm:ss.SSS", Locale.ROOT).format(new Date());
            SharedPreferences p=context.getApplicationContext().getSharedPreferences(PREF,0);
            String log=p.getString("events","")+stamp+" "+status+"\n";
            String[] lines=log.split("\n");
            StringBuilder out=new StringBuilder();
            for(int i=Math.max(0,lines.length-60);i<lines.length;i++)out.append(lines[i]).append('\n');
            p.edit().putString("events",out.toString()).apply();
            Log.i("FSCallRing",status);
        }catch(RuntimeException ignored){}
    }
    static boolean notificationsAllowed(Context c){
        NotificationManager n=c.getSystemService(NotificationManager.class);
        return n.areNotificationsEnabled();
    }
    static String report(Context c){
        AudioManager a=c.getSystemService(AudioManager.class);
        NotificationManager n=c.getSystemService(NotificationManager.class);
        PowerManager p=c.getSystemService(PowerManager.class);
        StringBuilder b=new StringBuilder("FS ses tanılama / Native25\nAndroid API: "+Build.VERSION.SDK_INT+"\n");
        b.append("Telefon zil modu: ").append(a.getRingerMode()).append(" (0=sessiz, 1=titreşim, 2=sesli)\n");
        b.append("Zil ses seviyesi: ").append(a.getStreamVolume(AudioManager.STREAM_RING)).append('/').append(a.getStreamMaxVolume(AudioManager.STREAM_RING)).append('\n');
        b.append("Ses yönlendirme modu: ").append(a.getMode()).append('\n');
        b.append("DND filtre: ").append(n.getCurrentInterruptionFilter()).append(" (1=normal)\n");
        b.append("Bildirim izni: ").append(n.areNotificationsEnabled()).append('\n');
        b.append("Tam ekran izin: ").append(Build.VERSION.SDK_INT<34||n.canUseFullScreenIntent()).append('\n');
        b.append("Pil optimizasyonu dışında: ").append(p.isIgnoringBatteryOptimizations(c.getPackageName())).append('\n');
        b.append("Arka plan kısıtlı: ").append(Build.VERSION.SDK_INT>=28&&c.getSystemService(ActivityManager.class).isBackgroundRestricted()).append('\n');
        b.append("Uygulama çağrı sesi sessiz: ").append(CallRingtones.muted(c)).append('\n');
        String id=CallAlert.currentId(c);
        b.append("Bekleyen görünür çağrı: ").append(!id.isEmpty()&&CallAlert.visible(c,id)).append('\n');
        try {
            NotificationChannel ch=n.getNotificationChannel(CallRingtones.currentChannel(c));
            if(ch!=null){
                b.append("Çağrı kanalı önem: ").append(ch.getImportance()).append('\n');
                b.append("Çağrı kanalı zil ayarlı: ").append(ch.getSound()!=null).append('\n');
                b.append("Çağrı kanalı titreşim: ").append(ch.shouldVibrate()).append('\n');
                NotificationChannel vis=n.getNotificationChannel("fs_native_call_display_v1_"+ch.getId());
                if(vis!=null)b.append("Görsel çağrı kanalı önem: ").append(vis.getImportance()).append('\n');
            }
        }catch(RuntimeException ignored){}
        b.append("\nSon teknik olaylar:\n").append(c.getSharedPreferences(PREF,0).getString("events","Henüz olay kaydı yok."));
        return b.toString();
    }
    static void show(Activity a) {
        String snapshot=report(a);
        android.widget.ScrollView sc=new android.widget.ScrollView(a);
        android.widget.TextView tv=new android.widget.TextView(a);
        tv.setText(snapshot);tv.setTextIsSelectable(true);tv.setPadding(24,16,24,16);sc.addView(tv);
        new AlertDialog.Builder(a).setTitle("Ses ve çağrı tanılama").setView(sc)
          .setPositiveButton("Raporu kopyala",(d,w)->a.getSystemService(ClipboardManager.class).setPrimaryClip(ClipData.newPlainText("FS ses tanılama",snapshot)))
          .setNeutralButton("Mesaj sesini dene",(d,w)->MessageSendFeedback.play(a))
          .setNegativeButton("Kapat",null).show();
    }
    private AudioDiagnostics(){}
}
