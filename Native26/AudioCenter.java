package com.fs.mesajlasma;

import android.app.*;
import android.content.*;
import android.media.*;
import android.net.Uri;
import android.os.*;

/** Single owner of incoming call ringtone, call vibration and sent-message feedback.
 * Android owns notification visibility/permissions; transport and PIN state remain in CallAlert.
 * All player and vibrator operations are serialized on the main looper.
 */
public final class AudioCenter extends Service {
    private static final int NOTICE=11;
    private static final Handler MAIN=new Handler(Looper.getMainLooper());
    private static final int NONE=0, SENT=1, RING=2, PREVIEW=3;
    private static MediaPlayer player;
    private static int owner=NONE;
    private static boolean prepared;
    private static String ringingId="";
    private static long prepareDeadline;
    private static Vibrator vibrator;
    private static boolean vibrationRequested;
    private String id="";
    private long deadline;
    private String policyId="";
    private boolean quiet;
    private boolean acknowledged;
    private long nextAttempt;
    private int attempts;
    private String lastPolicy="";
    private Uri playingUri;
    private Notification systemFallback;
    private boolean handedToSystem;

    private static void log(Context c,String event){AudioDiagnostics.event(c,event);}
    private static NotificationManager manager(Context c){return c.getSystemService(NotificationManager.class);}
    private static AudioAttributes ringtoneAttributes(){return new AudioAttributes.Builder()
        .setUsage(AudioAttributes.USAGE_NOTIFICATION_RINGTONE)
        .setContentType(AudioAttributes.CONTENT_TYPE_SONIFICATION).build();}
    private static boolean interruptions(Context c){return manager(c).getCurrentInterruptionFilter()==NotificationManager.INTERRUPTION_FILTER_ALL;}
    private static void releasePlayer(){
        MediaPlayer old=player;player=null;owner=NONE;prepared=false;prepareDeadline=0;
        if(old!=null){try{old.release();}catch(RuntimeException ignored){}}
    }
    private static void releasePlayer(int expected){if(owner==expected)releasePlayer();}
    private static boolean playing(){
        try{return player!=null&&prepared&&player.isPlaying();}catch(RuntimeException e){return false;}
    }
    private static void stopVibration(){
        if(vibrator!=null){try{vibrator.cancel();}catch(RuntimeException ignored){}}
        vibrator=null;vibrationRequested=false;
    }
    private static void buzz(Context c){
        if(vibrationRequested)return;
        try{
            vibrator=Build.VERSION.SDK_INT>=31?c.getSystemService(VibratorManager.class).getDefaultVibrator():c.getSystemService(Vibrator.class);
            if(vibrator==null||!vibrator.hasVibrator()){log(c,"CALL: no vibrator available");return;}
            VibrationEffect effect=VibrationEffect.createWaveform(new long[]{0,550,350,550,1200},0);
            if(Build.VERSION.SDK_INT>=33)vibrator.vibrate(effect,new VibrationAttributes.Builder().setUsage(VibrationAttributes.USAGE_RINGTONE).build());
            else vibrator.vibrate(effect,ringtoneAttributes());
            vibrationRequested=true;
            log(c,"CALL: repeating vibration submitted to Android");
        }catch(RuntimeException e){log(c,"CALL: vibration error "+e.getClass().getSimpleName());}
    }
    private static void play(Context c,Uri uri,int kind,boolean loop){
        releasePlayer();
        MediaPlayer p=new MediaPlayer();player=p;owner=kind;
        try{
            p.setAudioAttributes(kind==PREVIEW?new AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_MEDIA).setContentType(AudioAttributes.CONTENT_TYPE_MUSIC).build():ringtoneAttributes());
            if(kind==RING)p.setWakeMode(c,PowerManager.PARTIAL_WAKE_LOCK);
            p.setDataSource(c,uri);p.setLooping(loop);
            p.setOnPreparedListener(ready->{
                if(player!=ready)return;
                if(kind==RING&&!CallAlert.visible(c,ringingId)){releasePlayer();return;}
                try{
                    if(kind==PREVIEW&&!CallAlert.currentId(c).isEmpty()&&CallAlert.visible(c,CallAlert.currentId(c))){releasePlayer();return;}
                    prepared=true;ready.start();log(c,kind==RING?"CALL: player started":kind==PREVIEW?"PREVIEW: player started":"MESSAGE: player started");
                    if(kind==PREVIEW)MAIN.postDelayed(()->{if(player==ready&&owner==PREVIEW)releasePlayer();},30000);
                }
                catch(RuntimeException e){log(c,"AUDIO: start error "+e.getClass().getSimpleName());releasePlayer();}
            });
            p.setOnErrorListener((failed,what,extra)->{
                if(player==failed){log(c,"AUDIO: media error "+what+"/"+extra);releasePlayer();}
                return true;
            });
            p.setOnCompletionListener(done->{if(player==done){log(c,"MESSAGE: playback completed");releasePlayer();}});
            prepareDeadline=SystemClock.elapsedRealtime()+3000;
            p.prepareAsync();
        }catch(Exception e){log(c,"AUDIO: data source error "+e.getClass().getSimpleName());releasePlayer();}
    }
    static void stopPreview(){
        if(Looper.myLooper()==Looper.getMainLooper())releasePlayer(PREVIEW);
        else MAIN.post(()->releasePlayer(PREVIEW));
    }
    static void preview(Context context,String selection){
        Context c=context.getApplicationContext();
        MAIN.post(()->{
            String pending=CallAlert.currentId(c);
            if(owner==RING||!pending.isEmpty()&&CallAlert.visible(c,pending)||!CallRingtones.valid(selection))return;
            Uri uri=CallRingtones.sound(c,selection);
            if(uri!=null)play(c,uri,PREVIEW,true);
            else log(c,"PREVIEW: selected ringtone unavailable");
            MediaPlayer expected=player;
            MAIN.postDelayed(()->{if(player==expected&&owner==PREVIEW&&!prepared)releasePlayer();},3500);
        });
    }
    static void sent(Context context){
        Context c=context.getApplicationContext();
        MAIN.post(()->{
            String pending=CallAlert.currentId(c);
            if(!pending.isEmpty()&&CallAlert.visible(c,pending)){log(c,"MESSAGE: incoming call owns audio");return;}
            AudioManager a=c.getSystemService(AudioManager.class);
            if(!AudioFeedbackPolicy.sound(a.getRingerMode(),a.getStreamVolume(AudioManager.STREAM_RING),interruptions(c),true)){
                log(c,"MESSAGE: phone sound policy blocked playback");return;
            }
            play(c,Uri.parse("android.resource://"+c.getPackageName()+"/raw/fs_message_sent"),SENT,false);
            MediaPlayer expected=player;
            MAIN.postDelayed(()->{if(player==expected&&owner==SENT){log(c,"MESSAGE: playing="+playing());}},100);
            MAIN.postDelayed(()->{if(player==expected&&owner==SENT)releasePlayer();},3500);
        });
    }
    /** All authenticated incoming message notifications retain the user's Android channel policy. */
    static void messageNotice(Context c,String tag,int number,Notification notice){
        manager(c).notify(tag,number,notice);
        log(c,"MESSAGE: incoming notification posted");
    }
    /** Called by CallAlert after verified state is committed. No optimistic audible receipt. */
    static boolean present(Context c,String id,long remaining,NotificationChannel policy,Notification original,boolean silent){
        NotificationManager n=manager(c);
        if(remaining<=0||!n.areNotificationsEnabled()||policy==null||policy.getImportance()==NotificationManager.IMPORTANCE_NONE){
            log(c,"CALL: notifications disabled or expired");return false;
        }
        stopPreview();
        if(policy.getImportance()<NotificationManager.IMPORTANCE_DEFAULT){
            n.notify(NOTICE,original);log(c,"CALL: low importance system notice");return true;
        }
        String visualId="fs_native_call_display_v1_"+policy.getId();
        NotificationChannel visual=n.getNotificationChannel(visualId);
        if(visual==null){
            visual=new NotificationChannel(visualId,"Gelen arama ekranı",policy.getImportance());
            visual.setSound(null,null);visual.enableVibration(false);
            visual.setLockscreenVisibility(Notification.VISIBILITY_PRIVATE);n.createNotificationChannel(visual);
        }
        // Do not circumvent a user's explicit system channel settings.
        if(visual.getImportance()==NotificationManager.IMPORTANCE_NONE){log(c,"CALL: visual channel blocked");return false;}
        if(visual.getImportance()<NotificationManager.IMPORTANCE_DEFAULT||visual.getSound()!=null||visual.shouldVibrate()){
            Notification userNotice=Notification.Builder.recoverBuilder(c,original).setChannelId(visualId).setOnlyAlertOnce(true).build();
            n.notify(NOTICE,userNotice);log(c,"CALL: user-configured visual channel owns notification");return true;
        }
        Notification.Builder builder=Notification.Builder.recoverBuilder(c,original).setChannelId(visualId).setOnlyAlertOnce(true);
        if(Build.VERSION.SDK_INT>=31)builder.setForegroundServiceBehavior(Notification.FOREGROUND_SERVICE_IMMEDIATE);
        Notification screen=builder.build();screen.flags&=~Notification.FLAG_INSISTENT;
        Intent i=new Intent(c,AudioCenter.class).putExtra("id",id).putExtra("remaining",remaining)
            .putExtra("policy",policy.getId()).putExtra("quiet",silent).putExtra("notice",screen).putExtra("fallback",original);
        // Publish visible notification during the FCM callback; startForeground updates the same quiet ID.
        // Only one audible path is ever selected.
        n.notify(NOTICE,screen);
        try{c.startForegroundService(i);log(c,"CALL: foreground audio requested");}
        catch(RuntimeException e){log(c,"CALL: service denied; using Android notification "+e.getClass().getSimpleName());n.cancel(NOTICE);n.notify(NOTICE,original);}
        return true;
    }
    @SuppressWarnings("deprecation")
    private static Notification notification(Intent i,String key){return Build.VERSION.SDK_INT>=33?i.getParcelableExtra(key,Notification.class):(Notification)i.getParcelableExtra(key);}
    static void stopCall(Context context,String expected){
        Context c=context.getApplicationContext();
        MAIN.post(()->{
            if(AudioFeedbackPolicy.stopCall(ringingId,expected,CallAlert.visible(c,ringingId))){
                releasePlayer(RING);stopVibration();ringingId="";log(c,"CALL: explicit stop processed");
            }
        });
    }
    private final Runnable tick=new Runnable(){public void run(){
        if(!id.equals(ringingId)||!CallAlert.visible(AudioCenter.this,id)||SystemClock.elapsedRealtime()>=deadline){finish("dismissed or expired");return;}
        try{reconcile();}catch(RuntimeException e){log(AudioCenter.this,"CALL: policy error "+e.getClass().getSimpleName());}
        if(!handedToSystem&&id.equals(ringingId))MAIN.postDelayed(this,250);
    }};
    @Override public int onStartCommand(Intent i,int flags,int startId){
        if(i==null){finish("empty start");return START_NOT_STICKY;}
        String incoming=i.getStringExtra("id");Notification notice=notification(i,"notice");
        if(notice==null){finish("missing notice");return START_NOT_STICKY;}
        if(incoming==null||!CallAlert.visible(this,incoming)){
            if(!id.isEmpty()&&CallAlert.visible(this,id))return START_NOT_STICKY;
            finish("stale start");return START_NOT_STICKY;
        }
        try{startForeground(NOTICE,notice);}
        catch(RuntimeException e){
            log(this,"CALL: promotion denied "+e.getClass().getSimpleName());
            Notification fallback=notification(i,"fallback");
            if(incoming!=null&&CallAlert.visible(this,incoming)&&fallback!=null){manager(this).cancel(NOTICE);manager(this).notify(NOTICE,fallback);}
            MAIN.removeCallbacks(tick);releasePlayer(RING);stopVibration();ringingId="";stopForeground(STOP_FOREGROUND_DETACH);stopSelf();return START_NOT_STICKY;
        }
        if(incoming==null||!CallAlert.visible(this,incoming)){finish("stale invitation");return START_NOT_STICKY;}
        if(!incoming.equals(id)){releasePlayer();stopVibration();attempts=0;nextAttempt=0;acknowledged=false;lastPolicy="";playingUri=null;handedToSystem=false;}
        systemFallback=notification(i,"fallback");
        id=incoming;ringingId=id;policyId=i.getStringExtra("policy");quiet=i.getBooleanExtra("quiet",false);
        deadline=SystemClock.elapsedRealtime()+Math.max(0,Math.min(45000,i.getLongExtra("remaining",0)));
        MAIN.removeCallbacks(tick);log(this,"CALL: foreground service active");tick.run();return START_NOT_STICKY;
    }
    private void reconcile(){
        NotificationManager n=manager(this);AudioManager a=getSystemService(AudioManager.class);
        NotificationChannel ch=n.getNotificationChannel(policyId);
        boolean allowed=n.areNotificationsEnabled()&&interruptions(this)&&ch!=null&&ch.getImportance()>=NotificationManager.IMPORTANCE_DEFAULT;
        if(!n.areNotificationsEnabled()||ch==null||ch.getImportance()==NotificationManager.IMPORTANCE_NONE){finish("notification permission or channel revoked");return;}
        int mode=a.getRingerMode();int volume=a.getStreamVolume(AudioManager.STREAM_RING);
        boolean audible=AudioFeedbackPolicy.sound(mode,volume,allowed,ch!=null&&ch.getSound()!=null&&!quiet&&!CallRingtones.muted(this));
        boolean vibrate=AudioFeedbackPolicy.vibration(mode,allowed,ch!=null&&ch.shouldVibrate());
        String state="mode="+mode+" volume="+volume+" allowed="+allowed+" ring="+audible+" vibrate="+vibrate;
        if(!state.equals(lastPolicy)){lastPolicy=state;log(this,"CALL: "+state);}
        if(!audible){releasePlayer(RING);attempts=0;nextAttempt=0;playingUri=null;}
        else {
            Uri wanted=ch.getSound();
            if(playingUri!=null&&!playingUri.equals(wanted)){releasePlayer(RING);attempts=0;nextAttempt=0;}
            playingUri=wanted;
            long now=SystemClock.elapsedRealtime();
            if(owner==RING&&!prepared&&now>prepareDeadline){log(this,"CALL: player preparation timed out");releasePlayer(RING);}
            if(owner==RING&&prepared&&!playing()){log(this,"CALL: player stopped unexpectedly");releasePlayer(RING);}
            if(owner!=RING&&now>=nextAttempt&&attempts<4){
                nextAttempt=now+1000;attempts++;
                Uri source=attempts<=2?wanted:attempts==3?RingtoneManager.getActualDefaultRingtoneUri(this,RingtoneManager.TYPE_RINGTONE):Uri.parse("android.resource://"+getPackageName()+"/raw/fs_ring_classic");
                if(source!=null)play(this,source,RING,true);
            }
            if(playing()&&owner==RING&&!acknowledged){acknowledged=true;log(this,"CALL: media player reports playback");CallAlertReceipt.send(this,id,"alerted");}
            if(attempts>=4&&owner!=RING&&now>=nextAttempt&&systemFallback!=null){
                log(this,"CALL: all native ringtone attempts failed; handing off to original Android notification");
                releasePlayer(RING);stopVibration();handedToSystem=true;
                stopForeground(STOP_FOREGROUND_DETACH);
                n.cancel(NOTICE);n.notify(NOTICE,systemFallback);
                ringingId="";stopSelf();return;
            }
        }
        if(vibrate)buzz(this);else if(vibrationRequested){stopVibration();log(this,"CALL: vibration stopped by policy");}
        if(!audible&&!acknowledged){acknowledged=true;CallAlertReceipt.send(this,id,"silent");}
    }
    private void finish(String why){
        MAIN.removeCallbacks(tick);releasePlayer(RING);stopVibration();
        if(ringingId.equals(id))ringingId="";
        String current=CallAlert.currentId(this);
        if(current.isEmpty()||current.equals(id))manager(this).cancel(NOTICE);
        log(this,"CALL: stop "+why);stopForeground(STOP_FOREGROUND_DETACH);stopSelf();
    }
    @Override public void onDestroy(){MAIN.removeCallbacks(tick);if(ringingId.equals(id)){releasePlayer(RING);stopVibration();ringingId="";}super.onDestroy();}
    @Override public IBinder onBind(Intent i){return null;}
}
