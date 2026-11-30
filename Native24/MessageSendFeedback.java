package com.fs.mesajlasma;

import android.app.NotificationManager;
import android.content.Context;
import android.media.AudioManager;
import android.media.ToneGenerator;
import android.os.Handler;
import android.os.Looper;
import android.util.Log;

final class MessageSendFeedback {
    private static final Handler MAIN = new Handler(Looper.getMainLooper());
    private static ToneGenerator tone;
    static void play(Context context) {
        Context c=context.getApplicationContext();
        MAIN.post(()->{
            AudioManager audio=c.getSystemService(AudioManager.class);
            NotificationManager nm=c.getSystemService(NotificationManager.class);
            if (!CallAlert.currentId(c).isEmpty() || audio.getMode()!=AudioManager.MODE_NORMAL
                    || !AudioFeedbackPolicy.sound(audio.getRingerMode(),audio.getStreamVolume(AudioManager.STREAM_RING),
                        nm.getCurrentInterruptionFilter()==NotificationManager.INTERRUPTION_FILTER_ALL,true)) return;
            try {
                release();
                final ToneGenerator next=new ToneGenerator(AudioManager.STREAM_RING,55);
                tone=next;
                boolean started=next.startTone(ToneGenerator.TONE_PROP_ACK,85);
                Log.i("FSCallRing",started?"message send tone requested":"message send tone rejected");
                MAIN.postDelayed(()->{if(tone==next)release();},180);
            }catch(RuntimeException e){release();Log.w("FSCallRing","message tone error: "+e.getClass().getSimpleName());}
        });
    }
    static void release() {
        if(tone!=null){try{tone.stopTone();tone.release();}catch(RuntimeException ignored){}tone=null;}
    }
    private MessageSendFeedback(){}
}
