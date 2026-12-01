package com.fs.mesajlasma;

import android.Manifest;
import android.app.Activity;
import android.app.KeyguardManager;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.graphics.Color;
import android.media.AudioManager;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.view.Gravity;
import android.view.WindowManager;
import android.webkit.*;
import android.widget.*;
import org.json.JSONObject;
import java.io.*;
import java.net.*;
import java.nio.charset.StandardCharsets;
import java.util.Arrays;
import java.util.Collections;

/** Isolated call UI, not a second entrance to MainActivity or its WebView. */
public final class LockedCallActivity extends Activity {
 private static final String ORIGIN="https://fs-locked-call.invalid";
 private static final int MEDIA=211;
 static LockedCallActivity active;
 private final Handler main=new Handler(Looper.getMainLooper());
 private String id,endpoint,accountToken,binding;
 private boolean video,closed,accepted,routing,serviceStarted,fetching;
 private volatile String config;
 private WebView web;
 private TextView status;
 private Button fallback;
 private int previousMode;
 private boolean previousSpeaker;
 private final Runnable verify=new Runnable(){public void run(){
  if(closed)return;
  try{if(endpoint!=null&&(!endpoint.equals(SecretStore.get(LockedCallActivity.this,"endpoint"))||!accountToken.equals(SecretStore.get(LockedCallActivity.this,"token"))||!binding.equals(SecretStore.get(LockedCallActivity.this,"push-binding")))){finishCall("");return;}}catch(Exception e){finishCall("");return;}
  main.postDelayed(this,1000);
 }};

 @Override public void onCreate(Bundle saved){super.onCreate(saved);
  id=getIntent().getStringExtra(CallAlert.ID);
  if(saved!=null||active!=null||!CallAlert.visible(this,id)){finish();return;}
  active=this;video=CallAlert.video(this,id);
  if(Build.VERSION.SDK_INT>=27){setShowWhenLocked(true);setTurnScreenOn(true);}
  else getWindow().addFlags(WindowManager.LayoutParams.FLAG_SHOW_WHEN_LOCKED|WindowManager.LayoutParams.FLAG_TURN_SCREEN_ON);
  getWindow().addFlags(WindowManager.LayoutParams.FLAG_SECURE|WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
  waiting("Görüşme hazırlanıyor…",false);
  MainActivity.lockForNativeCall(ok->{if(closed||isFinishing())return;if(!ok){waiting("Mevcut oturum güvenle kilitlenemedi.",true);return;}permissions();});
 }
 private void waiting(String text,boolean allowFallback){
  if(closed)return;
  LinearLayout root=new LinearLayout(this);root.setOrientation(LinearLayout.VERTICAL);root.setGravity(Gravity.CENTER);root.setPadding(24,24,24,24);root.setBackgroundColor(0xff17212b);
  status=new TextView(this);status.setTextColor(Color.WHITE);status.setTextSize(18);status.setGravity(Gravity.CENTER);status.setText(text);root.addView(status);
  if(allowFallback){fallback=new Button(this);fallback.setText("Güvenli girişle yanıtla");fallback.setOnClickListener(v->secureFallback());root.addView(fallback);}
  Button cancel=new Button(this);cancel.setText("Kapat");cancel.setOnClickListener(v->finishCall(""));root.addView(cancel);setContentView(root);
 }
 private void permissions(){
  if(!CallAlert.visible(this,id)){finishCall("Çağrı sona erdi.");return;}
  java.util.ArrayList<String> missing=new java.util.ArrayList<>();
  if(checkSelfPermission(Manifest.permission.RECORD_AUDIO)!=PackageManager.PERMISSION_GRANTED)missing.add(Manifest.permission.RECORD_AUDIO);
  if(video&&checkSelfPermission(Manifest.permission.CAMERA)!=PackageManager.PERMISSION_GRANTED)missing.add(Manifest.permission.CAMERA);
  if(!missing.isEmpty())requestPermissions(missing.toArray(new String[0]),MEDIA);else obtainTicket();
 }
 @Override public void onRequestPermissionsResult(int request,String[] permissions,int[] results){
  super.onRequestPermissionsResult(request,permissions,results);
  if(request!=MEDIA||closed)return;
  boolean granted=results.length>0;for(int result:results)granted&=result==PackageManager.PERMISSION_GRANTED;
  if(granted)obtainTicket();else waiting("Mikrofon veya kamera izni verilmedi.",true);
 }
 private void obtainTicket(){
  if(fetching||closed)return;fetching=true;
  new Thread(()->{
   try{
    synchronized(SecretStore.class){
     if(!"true".equals(SecretStore.get(this,"available"))||!CallAlert.visible(this,id))throw new SecurityException();
     endpoint=SecretStore.get(this,"endpoint");accountToken=SecretStore.get(this,"token");binding=SecretStore.get(this,"push-binding");
    }
    if(endpoint==null||accountToken==null||binding==null||binding.isEmpty())throw new SecurityException();
    URI uri=new URI(endpoint);
    if(!"https".equals(uri.getScheme())||uri.getHost()==null||uri.getUserInfo()!=null||uri.getQuery()!=null||uri.getFragment()!=null)throw new SecurityException();
    String root=endpoint.replaceAll("/+$","");
    HttpURLConnection http=(HttpURLConnection)new URL(root+"/api/calls/locked-ticket").openConnection();
    JSONObject result;
    try{
     http.setInstanceFollowRedirects(false);http.setRequestMethod("POST");http.setConnectTimeout(4000);http.setReadTimeout(6000);
     http.setRequestProperty("Authorization","Bearer "+accountToken);http.setRequestProperty("X-FS-Push-Binding",binding);http.setRequestProperty("Content-Type","application/json");
     byte[] data=new JSONObject().put("callId",id).toString().getBytes(StandardCharsets.UTF_8);http.setDoOutput(true);http.setFixedLengthStreamingMode(data.length);
     try(OutputStream out=http.getOutputStream()){out.write(data);}
     if(http.getResponseCode()!=200)throw new IOException("Ticket unavailable");
     try(InputStream in=http.getInputStream();ByteArrayOutputStream out=new ByteArrayOutputStream()){byte[] buf=new byte[1024];int n;while((n=in.read(buf))!=-1){out.write(buf,0,n);if(out.size()>65536)throw new IOException("Ticket too large");}result=new JSONObject(out.toString("UTF-8"));}
    }finally{http.disconnect();}
    if(!id.equals(result.optString("callId"))||!CallWindowPolicy.validId(result.optString("room"))||!result.optString("ticket").matches("[A-Za-z0-9_-]{43}")||result.optJSONArray("iceServers")==null||result.optBoolean("video",!video)!=video)throw new SecurityException();
    JSONObject limited=new JSONObject().put("ticket",result.getString("ticket")).put("room",result.getString("room")).put("callId",id).put("video",video).put("iceServers",result.getJSONArray("iceServers")).put("socket","wss"+root.substring(5)+"/api/calls/locked-socket").put("name",CallAlert.displayName(this,id));
    synchronized(SecretStore.class){if(!"true".equals(SecretStore.get(this,"available"))||!endpoint.equals(SecretStore.get(this,"endpoint"))||!accountToken.equals(SecretStore.get(this,"token"))||!binding.equals(SecretStore.get(this,"push-binding")))throw new SecurityException();}
    runOnUiThread(()->{if(closed||isFinishing())return;if(!CallAlert.visible(this,id)){finishCall("Çağrı sona erdi.");return;}config=limited.toString();openWeb();});
   }catch(Exception e){runOnUiThread(()->{if(!closed&&!isFinishing())waiting("Şifresiz bağlantı kurulamadı.",true);});}
  },"fs-call-ticket").start();
 }
 private void openWeb(){
  try{
   AudioManager audio=getSystemService(AudioManager.class);previousMode=audio.getMode();previousSpeaker=audio.isSpeakerphoneOn();audio.setMode(AudioManager.MODE_IN_COMMUNICATION);routing=true;audio.setSpeakerphoneOn(video);
   startForegroundService(new Intent(this,LockedCallService.class).putExtra("video",video).putExtra(CallAlert.ID,id));serviceStarted=true;
   web=new WebView(this);WebSettings settings=web.getSettings();settings.setJavaScriptEnabled(true);settings.setDomStorageEnabled(false);settings.setAllowFileAccess(false);settings.setAllowContentAccess(false);settings.setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW);settings.setMediaPlaybackRequiresUserGesture(false);
   web.addJavascriptInterface(new Bridge(),"FSCall");
   web.setWebViewClient(new WebViewClient(){
    @Override public boolean shouldOverrideUrlLoading(WebView v,WebResourceRequest request){return true;}
    @Override public WebResourceResponse shouldInterceptRequest(WebView v,WebResourceRequest request){
     Uri u=request.getUrl();String path=u.getPath();
     if(!ORIGIN.equals(u.getScheme()+"://"+u.getHost())||u.getPort()!=-1||u.getQuery()!=null||!Arrays.asList("/index.html","/call.css","/call.mjs","/locked-media.mjs").contains(path))return blocked();
     try{String type=path.endsWith(".html")?"text/html":path.endsWith(".css")?"text/css":"application/javascript";return new WebResourceResponse(type,"UTF-8",getAssets().open("web/locked-call"+path));}catch(IOException ex){return blocked();}
    }
   });
   web.setWebChromeClient(new WebChromeClient(){
    @Override public void onPermissionRequest(PermissionRequest request){runOnUiThread(()->{
     if(closed||!ORIGIN.equals(request.getOrigin().toString().replaceAll("/$",""))){request.deny();return;}
     for(String resource:request.getResources()){
      if(PermissionRequest.RESOURCE_AUDIO_CAPTURE.equals(resource)&&checkSelfPermission(Manifest.permission.RECORD_AUDIO)==PackageManager.PERMISSION_GRANTED)continue;
      if(video&&PermissionRequest.RESOURCE_VIDEO_CAPTURE.equals(resource)&&checkSelfPermission(Manifest.permission.CAMERA)==PackageManager.PERMISSION_GRANTED)continue;
      request.deny();return;
     }request.grant(request.getResources());
    });}
   });
   setContentView(web);web.loadUrl(ORIGIN+"/index.html");main.post(verify);
  }catch(Exception e){finishCall("Görüşme başlatılamadı.");}
 }
 private WebResourceResponse blocked(){return new WebResourceResponse("text/plain","UTF-8",403,"Forbidden",Collections.emptyMap(),new ByteArrayInputStream(new byte[0]));}
 private final class Bridge {
  @JavascriptInterface public synchronized String takeConfig(){String once=config;config=null;return once==null?"":once;}
  @JavascriptInterface public void accepted(){runOnUiThread(()->{if(!closed&&!accepted){accepted=true;CallAlert.dismissIfMatches(LockedCallActivity.this,id);}});}
  @JavascriptInterface public void speaker(boolean on){runOnUiThread(()->{if(!closed&&routing)getSystemService(AudioManager.class).setSpeakerphoneOn(on);});}
  @JavascriptInterface public void finishCall(String error){runOnUiThread(()->LockedCallActivity.this.finishCall(error==null?"":error));}
 }
 private void secureFallback(){
  if(closed||!CallAlert.visible(this,id)){finishCall("");return;}
  Runnable open=()->{if(closed||!CallAlert.visible(this,id)){finishCall("");return;}CallAlert.requestAnswer(this,id);startActivity(new Intent(this,MainActivity.class).addFlags(Intent.FLAG_ACTIVITY_CLEAR_TOP|Intent.FLAG_ACTIVITY_SINGLE_TOP));finish();};
  KeyguardManager keyguard=getSystemService(KeyguardManager.class);
  if(keyguard.isKeyguardLocked())keyguard.requestDismissKeyguard(this,new KeyguardManager.KeyguardDismissCallback(){@Override public void onDismissSucceeded(){open.run();}});else open.run();
 }
 static void serviceFailure(){LockedCallActivity current=active;if(current!=null)current.runOnUiThread(()->current.finishCall("Android görüşme izni kullanılamadı."));}
 private void finishCall(String error){
  if(closed)return;closed=true;if(error!=null&&!error.isEmpty())Toast.makeText(this,error,Toast.LENGTH_SHORT).show();
  if(accepted&&!getSystemService(KeyguardManager.class).isKeyguardLocked())startActivity(new Intent(this,MainActivity.class).addFlags(Intent.FLAG_ACTIVITY_CLEAR_TOP|Intent.FLAG_ACTIVITY_SINGLE_TOP));
  finish();
 }
 @Override public void onBackPressed(){if(web!=null&&!closed){web.evaluateJavascript("document.getElementById('end')?.click()",null);main.postDelayed(()->finishCall(""),800);}else finishCall("");}
 @Override protected void onDestroy(){
  closed=true;main.removeCallbacksAndMessages(null);config=null;accountToken=null;binding=null;endpoint=null;
  if(web!=null){web.removeJavascriptInterface("FSCall");web.destroy();web=null;}
  if(serviceStarted)stopService(new Intent(this,LockedCallService.class));
  if(routing){try{AudioManager a=getSystemService(AudioManager.class);a.setSpeakerphoneOn(previousSpeaker);a.setMode(previousMode);}catch(Exception ignored){}}
  if(active==this)active=null;super.onDestroy();
 }
}
