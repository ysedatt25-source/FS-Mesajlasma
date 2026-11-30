package com.fs.mesajlasma;

import android.app.*;
import android.content.*;
import android.media.*;
import android.net.Uri;
import android.os.*;
import android.util.Log;

/** Native ringing lifetime is separate from the notification channel's audio playback. */
public final class NativeCallRingService extends Service {
    private static final String TAG = "FSCallRing";
    private static final int ID = 11;
    private final Handler handler = new Handler(Looper.getMainLooper());
    private String callId = "";
    private long endAt;
    private Ringtone ringtone;
    private Vibrator vibrator;
    private boolean vibrating;
    private boolean ringWanted;
    private boolean vibrationWanted;
    private Uri sound;
    private long nextRingAttempt;
    private boolean lastPlaying;
    private String lastPolicy="";
    private final Runnable tick = new Runnable() {
        @Override public void run() {
            if (!CallAlert.visible(NativeCallRingService.this, callId)
                    || SystemClock.elapsedRealtime() >= endAt) {
                AudioDiagnostics.event(NativeCallRingService.this,"CALL: dismissed or expired; stopping");
                finishRinging(); return;
            }
            try{applySoundPolicy();}catch(RuntimeException e){AudioDiagnostics.event(NativeCallRingService.this,"CALL: playback policy error "+e.getClass().getSimpleName());}
            handler.postDelayed(this, 400);
        }
    };
    static boolean offer(Context c, String id, long remaining, NotificationChannel policy, Notification original) {
        NotificationManager nm = c.getSystemService(NotificationManager.class);
        AudioDiagnostics.event(c,"CALL: offer received; importance="+policy.getImportance()+" sound="+(policy.getSound()!=null)+" vibrate="+policy.shouldVibrate());
        if (remaining <= 0 || !nm.areNotificationsEnabled()
                || policy.getImportance() < NotificationManager.IMPORTANCE_DEFAULT) {
            AudioDiagnostics.event(c,"CALL: native path unavailable; system notification policy retained");
            return false;
        }
        try {
            // Keep the existing user-controlled channel as the ringtone/vibration policy.
            // A distinct, soundless visual channel prevents two simultaneous ringers.
            String displayId = "fs_native_call_display_v1_" + policy.getId();
            NotificationChannel display = nm.getNotificationChannel(displayId);
            if (display == null) {
                display = new NotificationChannel(displayId, "Gelen arama ekranı", policy.getImportance());
                display.setSound(null, null);
                display.enableVibration(false);
                display.setLockscreenVisibility(Notification.VISIBILITY_PRIVATE);
                nm.createNotificationChannel(display);
            }
            if (display.getImportance() < NotificationManager.IMPORTANCE_DEFAULT) {
                AudioDiagnostics.event(c,"CALL: visual channel silenced by Android settings");
                // Respect the user's visual channel setting, but retain a visible low-priority notice if permitted.
                if(display.getImportance()!=NotificationManager.IMPORTANCE_NONE) {
                    nm.notify(ID,Notification.Builder.recoverBuilder(c,original).setChannelId(displayId).build());
                }
                return true;
            }
            // If a user explicitly changes the visual channel to make its own sound,
            // retain the system-only path instead of playing two ringers.
            if (display.getSound() != null || display.shouldVibrate()) {
                AudioDiagnostics.event(c,"CALL: visual channel has user sound/vibration; system fallback");
                return false;
            }
            Notification.Builder builder = Notification.Builder.recoverBuilder(c, original)
                    .setChannelId(displayId).setOnlyAlertOnce(true);
            if (Build.VERSION.SDK_INT >= 31)
                builder.setForegroundServiceBehavior(Notification.FOREGROUND_SERVICE_IMMEDIATE);
            Notification visual = builder.build();
            visual.flags &= ~Notification.FLAG_INSISTENT;
            Intent i = new Intent(c, NativeCallRingService.class)
                    .putExtra("id", id).putExtra("remaining", remaining)
                    .putExtra("sound", policy.getSound() == null ? "" : policy.getSound().toString())
                    .putExtra("vibrate", policy.shouldVibrate())
                    .putExtra("visual", visual).putExtra("fallback", original);
            // Single notification owner: startForeground posts the visual call exactly once.
            // If Android refuses the service start, CallAlert posts the original audible fallback.
            c.startForegroundService(i);
            AudioDiagnostics.event(c,"CALL: foreground service requested");
            return true;
        } catch (RuntimeException e) {
            AudioDiagnostics.event(c,"CALL: foreground service rejected; fallback "+e.getClass().getSimpleName());
            return false;
        }
    }
    @SuppressWarnings("deprecation")
    private static Notification note(Intent i, String key) {
        return Build.VERSION.SDK_INT >= 33 ? i.getParcelableExtra(key, Notification.class) :
                (Notification) i.getParcelableExtra(key);
    }
    @Override public int onStartCommand(Intent i, int flags, int startId) {
        if (i == null) { finishRinging(); return START_NOT_STICKY; }
        String incoming = i.getStringExtra("id");
        Notification visual = note(i, "visual");
        if (visual == null) { finishRinging(); return START_NOT_STICKY; }
        try {
            startForeground(ID, visual);
        } catch (RuntimeException e) {
            AudioDiagnostics.event(this,"CALL: foreground promotion failed "+e.getClass().getSimpleName());
            Notification fallback = note(i, "fallback");
            if (fallback != null && CallAlert.visible(this, incoming)) {
                NotificationManager nm = getSystemService(NotificationManager.class);
                nm.cancel(ID);
                nm.notify(ID, fallback);
            }
            handler.removeCallbacks(tick);
            stopAudio();
            stopForeground(STOP_FOREGROUND_DETACH);
            stopSelf();
            return START_NOT_STICKY;
        }
        if (incoming == null || !CallAlert.visible(this, incoming)) {
            AudioDiagnostics.event(this,"CALL: no longer visible at foreground service start");
            if(CallAlert.currentId(this).isEmpty()||incoming!=null&&incoming.equals(CallAlert.currentId(this))) {
                getSystemService(NotificationManager.class).cancel(ID);
            }
            finishRinging(); return START_NOT_STICKY;
        }
        if (!incoming.equals(callId)) stopAudio();
        MessageSendFeedback.release();
        handler.removeCallbacks(tick);
        callId = incoming;
        endAt = SystemClock.elapsedRealtime() + Math.max(0, Math.min(60000, i.getLongExtra("remaining", 0)));
        String uri = i.getStringExtra("sound");
        sound = uri == null || uri.isEmpty() ? null : Uri.parse(uri);
        ringWanted = sound != null;
        vibrationWanted = i.getBooleanExtra("vibrate", false);
        AudioDiagnostics.event(this,"CALL: foreground ringing started");
        tick.run();
        return START_NOT_STICKY;
    }
    private void applySoundPolicy() {
        AudioManager audio = getSystemService(AudioManager.class);
        NotificationManager nm = getSystemService(NotificationManager.class);
        // Respect OS DND; do not bypass the user's interruption policy.
        boolean allowed = nm.areNotificationsEnabled()
                && nm.getCurrentInterruptionFilter() == NotificationManager.INTERRUPTION_FILTER_ALL;
        int mode = audio.getRingerMode();
        boolean play = AudioFeedbackPolicy.sound(mode, audio.getStreamVolume(AudioManager.STREAM_RING), allowed, ringWanted && !CallRingtones.muted(this));
        boolean buzz = AudioFeedbackPolicy.vibration(mode, allowed, vibrationWanted);
        String snapshot="mode="+mode+" volume="+audio.getStreamVolume(AudioManager.STREAM_RING)+" allowed="+allowed+" sound="+play+" vibration="+buzz;
        if(!snapshot.equals(lastPolicy)){lastPolicy=snapshot;AudioDiagnostics.event(this,"CALL: "+snapshot);}
        AudioAttributes attrs = new AudioAttributes.Builder()
                .setUsage(AudioAttributes.USAGE_NOTIFICATION_RINGTONE)
                .setContentType(AudioAttributes.CONTENT_TYPE_SONIFICATION).build();
        if (!play && ringtone != null) { ringtone.stop(); ringtone = null; }
        if (play && (ringtone == null || !safePlaying()) && SystemClock.elapsedRealtime() >= nextRingAttempt) {
            nextRingAttempt = SystemClock.elapsedRealtime() + 1000;
            if (ringtone != null) { ringtone.stop(); ringtone = null; }
            try {
                ringtone = RingtoneManager.getRingtone(this, sound);
                if (ringtone == null) ringtone = RingtoneManager.getRingtone(this,
                        RingtoneManager.getDefaultUri(RingtoneManager.TYPE_RINGTONE));
                if (ringtone != null) {
                    ringtone.setAudioAttributes(attrs);
                    if (Build.VERSION.SDK_INT >= 28) ringtone.setLooping(true);
                    ringtone.play();
                }
            } catch (RuntimeException e) {
                AudioDiagnostics.event(this,"CALL: ringtone failure "+e.getClass().getSimpleName());
                ringtone = null;
            }
        }
        boolean playing = safePlaying();
        if (playing != lastPlaying) {
            AudioDiagnostics.event(this,playing ? "CALL: ringtone playback active" : "CALL: ringtone playback stopped");
            lastPlaying = playing;
        }
        if (!buzz && vibrating) {
            if (vibrator != null) vibrator.cancel();
            vibrating = false;
            AudioDiagnostics.event(this,"CALL: vibration cancelled by sound policy");
        }
        if (buzz && !vibrating) {
            try {
                vibrator = Build.VERSION.SDK_INT >= 31 ?
                        getSystemService(VibratorManager.class).getDefaultVibrator() : getSystemService(Vibrator.class);
                if (vibrator != null && vibrator.hasVibrator()) {
                    VibrationEffect effect = VibrationEffect.createWaveform(new long[]{0, 450, 250, 450, 1000}, 0);
                    if (Build.VERSION.SDK_INT >= 33) {
                        vibrator.vibrate(effect, new VibrationAttributes.Builder()
                                .setUsage(VibrationAttributes.USAGE_RINGTONE).build());
                    } else vibrator.vibrate(effect, attrs);
                    vibrating = true;
                    AudioDiagnostics.event(this,"CALL: repeating vibration requested");
                }
            } catch (RuntimeException e) {
                AudioDiagnostics.event(this,"CALL: vibration failure "+e.getClass().getSimpleName());
            }
        }
    }
    private boolean safePlaying() {
        try{return ringtone!=null&&ringtone.isPlaying();}catch(RuntimeException e){return false;}
    }
    private void stopAudio() {
        if (ringtone != null) { try{ringtone.stop();}catch(RuntimeException ignored){} ringtone = null; }
        if (vibrator != null) { try{vibrator.cancel();}catch(RuntimeException ignored){} vibrator = null; }
        vibrating = false;
        lastPlaying = false;
        nextRingAttempt = 0;
        lastPolicy="";
        AudioDiagnostics.event(this,"CALL: ringtone and vibration cleanup completed");
    }
    private void finishRinging() {
        handler.removeCallbacks(tick);
        stopAudio();
        // Never remove a newer call's notification or a fallback on promotion failure.
        if (!callId.isEmpty() && (CallAlert.currentId(this).isEmpty() || callId.equals(CallAlert.currentId(this)))) {
            getSystemService(NotificationManager.class).cancel(ID);
        }
        stopForeground(STOP_FOREGROUND_DETACH);
        stopSelf();
    }
    @Override public void onDestroy() { handler.removeCallbacks(tick); stopAudio(); super.onDestroy(); }
    @Override public IBinder onBind(Intent intent) { return null; }
}
