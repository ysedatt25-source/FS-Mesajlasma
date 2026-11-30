package com.fs.mesajlasma;

import android.app.NotificationManager;
import android.content.Context;
import android.media.AudioAttributes;
import android.media.AudioManager;
import android.media.MediaPlayer;
import android.os.Handler;
import android.os.Looper;

final class MessageSendFeedback {
    private static final Handler MAIN = new Handler(Looper.getMainLooper());
    private static MediaPlayer player;
    static void play(Context context) {
        Context c=context.getApplicationContext();
        MAIN.post(()->{
            AudioManager audio=c.getSystemService(AudioManager.class);
            NotificationManager nm=c.getSystemService(NotificationManager.class);
            String id=CallAlert.currentId(c);
            if (!id.isEmpty() && CallAlert.visible(c,id)) {
                AudioDiagnostics.event(c,"MESSAGE: suppressed by live incoming call");return;
            }
            if (!AudioFeedbackPolicy.sound(audio.getRingerMode(),audio.getStreamVolume(AudioManager.STREAM_RING),
                    nm.getCurrentInterruptionFilter()==NotificationManager.INTERRUPTION_FILTER_ALL,true)) {
                AudioDiagnostics.event(c,"MESSAGE: suppressed by system sound policy");return;
            }
            try {
                release();
                AudioAttributes attrs=new AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_NOTIFICATION_RINGTONE)
                    .setContentType(AudioAttributes.CONTENT_TYPE_SONIFICATION).build();
                final MediaPlayer next=MediaPlayer.create(c,R.raw.fs_message_sent,attrs,0);
                if(next==null){AudioDiagnostics.event(c,"MESSAGE: media player could not open sound");return;}
                player=next;
                next.setOnCompletionListener(p->{if(player==p){AudioDiagnostics.event(c,"MESSAGE: playback completed");release();}});
                next.setOnErrorListener((p,what,extra)->{if(player==p){AudioDiagnostics.event(c,"MESSAGE: playback error "+what+"/"+extra);release();}return true;});
                next.start();
                AudioDiagnostics.event(c,"MESSAGE: playback started");
                MAIN.postDelayed(()->{if(player==next){try{AudioDiagnostics.event(c,"MESSAGE: isPlaying="+next.isPlaying());}catch(RuntimeException ignored){}}},45);
                MAIN.postDelayed(()->{if(player==next)release();},1000);
            }catch(RuntimeException e){release();AudioDiagnostics.event(c,"MESSAGE: error "+e.getClass().getSimpleName());}
        });
    }
    static void release() {
        if(player!=null){MediaPlayer p=player;player=null;try{p.release();}catch(RuntimeException ignored){}}
    }
    private MessageSendFeedback(){}
}
