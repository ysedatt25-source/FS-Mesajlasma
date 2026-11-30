package com.fs.mesajlasma;
import android.app.*;
import android.content.*;
import android.content.pm.ServiceInfo;
import android.os.*;

/** Foreground lifetime for the isolated call; never launches the chat WebView. */
public final class LockedCallService extends Service {
 static final String CHANNEL="fs-locked-active-call";
 @Override public void onCreate(){super.onCreate();getSystemService(NotificationManager.class).createNotificationChannel(new NotificationChannel(CHANNEL,"Aktif görüşme",NotificationManager.IMPORTANCE_LOW));}
 @Override public int onStartCommand(Intent i,int flags,int startId){
  try{
   String id=i==null?null:i.getStringExtra(CallAlert.ID);
   if(!CallWindowPolicy.validId(id)||LockedCallActivity.active==null){stopSelf();return START_NOT_STICKY;}
   boolean video=i.getBooleanExtra("video",false);
   Intent show=new Intent(this,LockedCallActivity.class).putExtra(CallAlert.ID,id).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK|Intent.FLAG_ACTIVITY_REORDER_TO_FRONT|Intent.FLAG_ACTIVITY_SINGLE_TOP);
   PendingIntent open=PendingIntent.getActivity(this,28,show,PendingIntent.FLAG_IMMUTABLE|PendingIntent.FLAG_UPDATE_CURRENT);
   Notification notice=new Notification.Builder(this,CHANNEL).setSmallIcon(R.drawable.ic_call_notification).setContentTitle("Görüşme sürüyor").setContentText("Aramaya geri dön").setContentIntent(open).setCategory(Notification.CATEGORY_CALL).setVisibility(Notification.VISIBILITY_PRIVATE).setOngoing(true).build();
   if(Build.VERSION.SDK_INT>=29)startForeground(28,notice,ServiceInfo.FOREGROUND_SERVICE_TYPE_MICROPHONE|(video?ServiceInfo.FOREGROUND_SERVICE_TYPE_CAMERA:0));else startForeground(28,notice);
  }catch(RuntimeException failure){LockedCallActivity.serviceFailure();stopSelf();}
  return START_NOT_STICKY;
 }
 @Override public IBinder onBind(Intent i){return null;}
 @Override public void onDestroy(){stopForeground(STOP_FOREGROUND_REMOVE);super.onDestroy();}
}
