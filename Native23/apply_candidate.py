#!/usr/bin/env python3
"""Apply the Native26 unified audio candidate after the pinned Native22 source is verified.
Abort on any unexpected source shape; do not overwrite unrelated changes."""
from pathlib import Path
import hashlib
import re
import math
import struct
import wave
root = Path(".")
base = root / "android/app/src/main"
alert = base / "java/com/fs/mesajlasma/CallAlert.java"
manifest = base / "AndroidManifest.xml"
service = base / "java/com/fs/mesajlasma/AudioCenter.java"
def replace_once(path, old, new):
    s = path.read_text(encoding="utf-8")
    if s.count(old) != 1:
        raise SystemExit(f"Unexpected source anchor in {path}: {old}")
    path.write_text(s.replace(old, new, 1), encoding="utf-8")
replace_once(alert, "manager.notify(11,notification);",
    "if(!AudioCenter.present(c,id,remaining,selected,notification,silent)){clear(c);return false;}")
replace_once(manifest, "<application", '<uses-permission android:name="android.permission.FOREGROUND_SERVICE_SPECIAL_USE"/>\n  <application')
replace_once(manifest, "</application>", '''<service android:name=".AudioCenter" android:exported="false" android:foregroundServiceType="specialUse">
    <property android:name="android.app.PROPERTY_SPECIAL_USE_FGS_SUBTYPE" android:value="Incoming VoIP ringing until answer, decline or timeout"/>
  </service>
  </application>''')
if service.exists():
    raise SystemExit("Unexpected existing AudioCenter")
service.write_bytes(Path("/tmp/fs-repository/Native26/AudioCenter.java").read_bytes())
# Trace failure boundaries without logging account, token, call ID or caller data.
push = root / "android/app/src/push/java/com/fs/mesajlasma/FirebasePush.java"
replace_once(push, '   JSONObject call=result.optJSONObject("ringing");',
    '   JSONObject call=result.optJSONObject("ringing"); AudioDiagnostics.event(this,call==null?"FCM: verified call absent":"FCM: verified call snapshot received");')
replace_once(push, '    CallAlert.post(this,call.optString("callId"),call.optLong("remainingMs",0),call.optBoolean("video",false),true,call.optBoolean("silent",false));}',
    '    boolean posted=CallAlert.post(this,call.optString("callId"),call.optLong("remainingMs",0),call.optBoolean("video",false),true,call.optBoolean("silent",false));AudioDiagnostics.event(this,posted?"FCM: call alert accepted":"FCM: call alert rejected");}')

# Log raw arrival before session validation, without reading or recording any identifiers.
raw_push = push.read_text(encoding="utf-8")
raw_push, count = re.subn(r'(void\s+onMessageReceived\s*\([^)]*\)\s*\{)',
    r'\1\n   String fsDiagKind=msg.getData().get("kind");if("call-wakeup-v1".equals(fsDiagKind)||"call-refresh-v1".equals(fsDiagKind))AudioDiagnostics.event(this,"FCM: raw call push arrived; priority="+msg.getPriority());',raw_push)
if count != 1:
    raise SystemExit("Unexpected Firebase message receiver signature")
push.write_text(raw_push,encoding="utf-8")
# Log the verified call push before the server fetch, so missing delivery is distinguishable.
replace_once(push,
    '   if(!allowed(this,"available"))return;\n   String prior=CallAlert.currentId(this);',
    '   AudioDiagnostics.event(this,"FCM: call wake/refresh received; priority="+msg.getPriority());\n   if(!allowed(this,"available")){AudioDiagnostics.event(this,"FCM: call unavailable by local setting");return;}\n   String prior=CallAlert.currentId(this);')

# Distinguish server/bridge dismissal from the service timeout. Keep lifecycle state unchanged.
replace_once(alert, "static synchronized void dismiss(Context c){",
    'static synchronized void dismiss(Context c){AudioCenter.stopCall(c,currentId(c));AudioDiagnostics.event(c,"CALL: dismiss requested");')
replace_once(alert, "static synchronized void clear(Context c){",
    'static synchronized void clear(Context c){AudioCenter.stopCall(c,currentId(c));AudioDiagnostics.event(c,"CALL: clear requested");')
# Native26: retain the pure shared policy, but do not install any of the old playback classes.
alert_source=alert.read_text(encoding="utf-8")
alert_source,count=re.subn(r'String status="displayed";.*?CallAlertReceipt\.send\(c,id,status\);', 'CallAlertReceipt.send(c,id,"displayed");', alert_source, flags=re.S)
if count!=1:
    raise SystemExit("Unexpected old optimistic call receipt block")
alert.write_text(alert_source,encoding="utf-8")
java_dir = base / "java/com/fs/mesajlasma"
policy = java_dir / "AudioFeedbackPolicy.java"
for target in (policy,):
    if target.exists():
        raise SystemExit(f"Unexpected existing {target}")
    target.write_bytes((Path("/tmp/fs-repository/Native24") / target.name).read_bytes())
diagnostics = java_dir / "AudioDiagnostics.java"
diagnostics.write_bytes(Path("/tmp/fs-repository/Native26/AudioDiagnostics.java").read_bytes())
message_notice = java_dir / "MessageNotice.java"
replace_once(message_notice, "n.notify(TAG+room,20,b.build());", "AudioCenter.messageNotice(c,TAG+room,20,b.build());")
# Original brief two-tone PCM, no externally licensed sound.
tone = base / "res/raw/fs_message_sent.wav"
rate=22050
frames=[]
for i in range(round(rate*.18)):
    t=i/rate
    fade=min(1,t/.008,max(0,(.18-t)/.05))
    value=.22*fade*(math.sin(2*math.pi*760*t)+.55*math.sin(2*math.pi*1120*t))
    frames.append(round(32767*value))
with wave.open(str(tone),"wb") as f:
    f.setparams((1,2,rate,0,"NONE","not compressed"))
    f.writeframes(struct.pack("<"+"h"*len(frames),*frames))
activity = java_dir / "MainActivity.java"
replace_once(activity,
    '@JavascriptInterface public void visibleMessageRoom(String room){MessageNotice.visibleRoom(room);}',
    '''@JavascriptInterface public void visibleMessageRoom(String room){MessageNotice.visibleRoom(room);}
  @JavascriptInterface public void messageSendSound(){runOnUiThread(()->{if(resumed&&!isFinishing()&&!isDestroyed()){AudioDiagnostics.event(MainActivity.this,"MESSAGE: bridge invoked");AudioCenter.sent(MainActivity.this);}});}
  @JavascriptInterface public void showAudioDiagnostics(){runOnUiThread(()->{if(!isFinishing()&&!isDestroyed())AudioDiagnostics.show(MainActivity.this);});}''')
# Remove the separate activity-owned ringtone preview player. Explicit previews use AudioCenter.
activity_src=activity.read_text(encoding="utf-8")
activity_src,n=re.subn(r' private MediaPlayer ringtonePreview;\n', '', activity_src)
if n!=1:raise SystemExit("Unexpected old ringtone preview field")
activity_src,n=re.subn(r' private final Handler ringtoneHandler=.*?\n private void previewRingtone\(String id\)\{[^\n]*\}\n',
    ' private void stopRingtonePreview(){AudioCenter.stopPreview();}\n private void previewRingtone(String id){if(!callAudioActive)AudioCenter.preview(this,id);}\n', activity_src, flags=re.S)
if n!=1 or 'ringtonePreview' in activity_src or 'ringtoneHandler' in activity_src:raise SystemExit("Legacy preview still present")
activity.write_text(activity_src,encoding="utf-8")
# Retain the original preview test requirement (loop, 30s, explicit stop), now against its new owner.
preview_test=root/"tests/call-ringtones.test.mjs"
replace_once(preview_test,
    r'assert.match(src,/p\.setLooping\(true\);p\.start\(\);ringtoneHandler\.postDelayed\(stopRingtoneTask,30000\)/);',
    r'''const center=readFileSync(new URL('../android/app/src/main/java/com/fs/mesajlasma/AudioCenter.java',import.meta.url),'utf8');assert.match(src,/AudioCenter\.preview\(this,id\)/);assert.match(src,/AudioCenter\.stopPreview\(\)/);assert.match(center,/play\(c,uri,PREVIEW,true\)/);assert.match(center,/p\.setLooping\(loop\)/);assert.match(center,/if\(kind==PREVIEW\)MAIN\.postDelayed\(\(\)->\{if\(player==ready&&owner==PREVIEW\)releasePlayer\(\);\},30000\)/);''')

app = root / "web/app.js"
# Route real successful sends, not generic HTTP requests or background queue retries.
# The existing encrypted send() already validates the session after API completion.
replace_once(app, "async function send(payload, room = state.room, fixedId = null, options = {}) {",
    '''const fsSentFeedbackHistory=new Set();
function fsSentFeedback(id,payload,room,options){
  if(options.fromQueue||["reaction","vote"].includes(payload.type)||state.page!=="chat"||state.room?.id!==room.id||fsSentFeedbackHistory.has(id))return;
  fsSentFeedbackHistory.add(id);
  if(fsSentFeedbackHistory.size>128)fsSentFeedbackHistory.delete(fsSentFeedbackHistory.values().next().value);
  try{window.FSNative?.messageSendSound?.();}catch{}
}
async function send(payload, room = state.room, fixedId = null, options = {}) {''')
replace_once(app, "assertEpoch(epoch);state.cache.set(id, { ...record, payload });",
    "assertEpoch(epoch);state.cache.set(id, { ...record, payload });fsSentFeedback(id,payload,room,options);")

# Keep the existing ringtone preferences, and append a user-visible diagnostic entry.
replace_once(app, "$('#ringtone-form').onsubmit=",
    '''if(typeof window.FSNative?.showAudioDiagnostics==='function'){
    const diagnosticButton=document.createElement('button');
    diagnosticButton.type='button';diagnosticButton.className='secondary';diagnosticButton.textContent='Ses ve çağrı tanılama';
    diagnosticButton.onclick=()=>window.FSNative.showAudioDiagnostics();
    $('#ringtone-form').append(diagnosticButton);
  }
  $('#ringtone-form').onsubmit=''')

# Story sticker rendering must not depend on the host's emoji font color support.
# Keep the original pixel regression unchanged; fix production preview and export together.
media_editor = root / "web/media-editor.js"
replace_once(media_editor,
    "c.fillText(item.emoji,item.x*canvas.width,item.y*canvas.height);",
    '''if(item.emoji==='❤️'||item.emoji==='❤'){
    c.save();c.translate(item.x*canvas.width,item.y*canvas.height);c.scale(font,font);
    const fill=c.createLinearGradient(0,-.45,0,.45);fill.addColorStop(0,'#ff5268');fill.addColorStop(1,'#d91635');
    c.fillStyle=fill;c.beginPath();c.moveTo(0,.43);
    c.bezierCurveTo(-.12,.30,-.49,.08,-.49,-.18);
    c.bezierCurveTo(-.49,-.46,-.17,-.54,0,-.29);
    c.bezierCurveTo(.17,-.54,.49,-.46,.49,-.18);
    c.bezierCurveTo(.49,.08,.12,.30,0,.43);c.closePath();c.fill();c.restore();
   }else{
    c.font=font+'px "Noto Color Emoji","Apple Color Emoji","Segoe UI Emoji",sans-serif';
    c.fillText(item.emoji,item.x*canvas.width,item.y*canvas.height);
   }''')

# Native26: direct-call dock has one explicit bottom anchor, independent of video/header flow.
# Keep the dedicated Bluetooth toggle; the separate audio-route menu is not another Bluetooth toggle.
replace_once(app,
    '["speaker", callAudioIcon(audio.route), callAudioLabel(audio.route), audio.route==="speaker"?"on":"", audio.route==="speaker"],',
    '["speaker", audio.route==="bluetooth"?"speaker":callAudioIcon(audio.route), audio.route==="bluetooth"?"Ses çıkışı":callAudioLabel(audio.route), audio.route==="speaker"?"on":"", audio.route==="speaker"],')
replace_once(app,
    'const label=bt?"Bluetooth":callAudioLabel(info.route);',
    'const label=bt?"Bluetooth":info.route==="bluetooth"?"Ses çıkışı":callAudioLabel(info.route);')
replace_once(app,
    'bt?"bluetooth":callAudioIcon(info.route),label',
    'bt?"bluetooth":info.route==="bluetooth"?"speaker":callAudioIcon(info.route),label')
style = root / "web/style.css"
dock_css = """
/* Native26 direct-call dock: the call surface, not header flex/grid, owns the anchor. */
#app .call.fs-premium.fs-direct-call {
  --fs-bottom-dock: 88px;
  position:relative;
  box-sizing:border-box;
  min-height:0;
  isolation:isolate;
  overflow:hidden;
}
#app .call.fs-premium.fs-direct-call > .controls {
  position:absolute !important;
  inset:auto max(8px,env(safe-area-inset-right)) max(12px,env(safe-area-inset-bottom)) max(8px,env(safe-area-inset-left)) !important;
  transform:none !important;
  margin:0 auto !important;
  width:auto !important;
  max-width:540px;
  min-height:0;
  display:flex !important;
  flex-direction:row;
  flex-wrap:nowrap;
  justify-content:center;
  align-items:center;
  gap:clamp(4px,1.4vw,10px);
  padding:8px 4px;
  box-sizing:border-box;
  z-index:12;
  background:transparent !important;
  border:0 !important;
  box-shadow:none !important;
  border-radius:0;
}
#app .call.fs-premium.fs-direct-call > .controls > .control {
  flex:1 1 0;
  min-width:0;
  max-width:74px;
  width:auto;
  margin:0;
  display:flex;
  flex-direction:column;
  align-items:center;
  justify-content:center;
}
#app .call.fs-premium.fs-direct-call > .controls > .control > button {
  box-sizing:border-box;
  width:clamp(44px,11vw,58px);
  height:clamp(44px,11vw,58px);
  flex:none;
  min-width:44px;
  min-height:44px;
}
#app .call.fs-premium.fs-direct-call > .controls > .control > span {
  display:none;
}
#app .call.fs-premium.fs-direct-call > .controls.hidden-controls {
  opacity:0;
  visibility:hidden;
  pointer-events:none;
}
#app .call.fs-premium.fs-direct-call:not(.fs-video-live) > .person {
  margin-bottom:calc(var(--fs-bottom-dock) + env(safe-area-inset-bottom)) !important;
}
#app .call.fs-premium.fs-direct-call > header {
  z-index:13;
}
#app .call.fs-premium.fs-direct-call video.local {
  bottom:calc(var(--fs-bottom-dock) + max(12px,env(safe-area-inset-bottom)));
}
@media(max-width:335px) {
  #app .call.fs-premium.fs-direct-call {--fs-bottom-dock:136px;}
  #app .call.fs-premium.fs-direct-call > .controls {
    display:grid !important;
    grid-template-columns:repeat(3,minmax(0,1fr));
    gap:6px;
  }
  #app .call.fs-premium.fs-direct-call > .controls > .control {
    width:100%;max-width:none;
    grid-row:auto;grid-column:auto;
  }
  #app .call.fs-premium.fs-direct-call > .controls > .control:has([data-action="end-call"]) {
    grid-column:3;grid-row:2;
  }
}
@media(orientation:landscape) and (max-height:500px) {
  #app .call.fs-premium.fs-direct-call {--fs-bottom-dock:70px;}
  #app .call.fs-premium.fs-direct-call > .controls {padding:5px 4px;}
  #app .call.fs-premium.fs-direct-call > .controls > .control > button {width:44px;height:44px;}
}
"""
with style.open("a",encoding="utf-8") as f:
    f.write("\n"+dock_css)
# Strengthen the existing real-template browser regression: it must actually be at the bottom
# and not merely fit somewhere inside the call screen (the previous test missed this defect).
dock_test = root / "tests/test_madde10_call_screen_browser.py"
replace_once(dock_test,
    "return {fits:dock.left",
    "return {bottomAnchored:dock.bottom>=r.bottom-40&&dock.top>r.top+r.height*.5,headerSeparate:dock.top>=c.querySelector('header').getBoundingClientRect().bottom,distinctBluetooth:[...c.querySelectorAll('.control button')].filter(b=>b.getAttribute('aria-label')==='Bluetooth').length<=1,fits:dock.left")

# Prevent cached legacy incoming channel from silently overriding the selected ringtone
# when it was never explicitly customized. Keep blocked or user-customized channels untouched.
ringtones = java_dir / "CallRingtones.java"
replace_once(ringtones,
    'if(!c.getSharedPreferences(PREFS,0).contains(KEY) && c.getSystemService(NotificationManager.class).getNotificationChannel("incoming")!=null) return "incoming";',
    '''if(!c.getSharedPreferences(PREFS,0).contains(KEY)){
            NotificationChannel old=c.getSystemService(NotificationManager.class).getNotificationChannel("incoming");
            if(old!=null){
                if(android.os.Build.VERSION.SDK_INT<30||old.hasUserSetSound()||old.hasUserSetImportance()||old.getImportance()<NotificationManager.IMPORTANCE_HIGH||!old.shouldVibrate()||old.getSound()==null)return "incoming";
                if(old.getSound()!=null&&old.getAudioAttributes()!=null&&old.getAudioAttributes().getUsage()==AudioAttributes.USAGE_NOTIFICATION_RINGTONE)return "incoming";
                AudioDiagnostics.event(c,"CALL: legacy uncustomized channel has no ringtone usage; selecting normal ringtone channel");
            }
        }''')

# Extend the existing Android test doubles to match the real Android APIs.
# Keep every prior assertion and add old-channel migration and explicit-user-choice cases.
channel_test=root/"tests/test_call_channel_runtime.py"
replace_once(channel_test, "STUBS={\n", """STUBS={
'android/os/Build.java':'''package android.os; public final class Build { public static final class VERSION { public static int SDK_INT=35; } }''',
'com/fs/mesajlasma/AudioDiagnostics.java':'''package com.fs.mesajlasma; import android.content.Context; final class AudioDiagnostics { static void event(Context c,String s){} }''',
""")
replace_once(channel_test,
    "public AudioAttributes attributes; public boolean vibration;",
    "public AudioAttributes attributes; public boolean userSound,userImportance; public boolean vibration;")
replace_once(channel_test,
    "public Uri getSound(){return sound;} public void enableVibration",
    "public Uri getSound(){return sound;} public AudioAttributes getAudioAttributes(){return attributes;} public boolean hasUserSetSound(){return userSound;} public boolean hasUserSetImportance(){return userImportance;} public boolean shouldVibrate(){return vibration;} public void enableVibration")
replace_once(channel_test,
    "public int usage; public static class Builder",
    "public int usage; public int getUsage(){return usage;} public static class Builder")
replace_once(channel_test,
    '  System.out.println("PASS production ringtone selection, mute migration, vibration, restoration and user controls");',
    '''  // Legacy channel migration: only a clearly uncustomized high-importance channel
  // with vibration already enabled and a non-ringtone audio usage may be replaced.
  Context oldDefault=new Context();
  NotificationChannel old=new NotificationChannel("incoming","legacy",4);
  old.setSound(android.net.Uri.parse("content:legacy"),new android.media.AudioAttributes.Builder().setUsage(5).build());
  old.enableVibration(true);oldDefault.manager.createNotificationChannel(old);
  check(!CallRingtones.currentChannel(oldDefault).equals("incoming"),"uncustomized legacy usage migrated");
  check(oldDefault.manager.getNotificationChannel("incoming")==old,"legacy channel untouched");
  for(int variant=0;variant<5;variant++){
   Context choice=new Context();NotificationChannel keep=new NotificationChannel("incoming","legacy",variant==2?2:4);
   keep.setSound(variant==3?null:android.net.Uri.parse("content:user"),new android.media.AudioAttributes.Builder().setUsage(5).build());
   keep.enableVibration(variant!=4);keep.userSound=variant==0||variant==3;keep.userImportance=variant==1;
   choice.manager.createNotificationChannel(keep);
   check(CallRingtones.currentChannel(choice).equals("incoming"),"user choice preserved "+variant);
  }
  android.os.Build.VERSION.SDK_INT=29;
  check(CallRingtones.currentChannel(oldDefault).equals("incoming"),"pre-30 legacy preserved");
  android.os.Build.VERSION.SDK_INT=35;
  System.out.println("PASS production ringtone selection, mute migration, vibration, restoration and user controls");''')

# Keep the direct call remote audio element outside #app (all screen renders replace #app).
# Preserve the video-swap validity guard and object-fit logic from the verified baseline.
app_source=app.read_text(encoding="utf-8")
start=app_source.index("function attachVideo() {")
end=app_source.index("function callElapsedLabel(",start)
old_attach=app_source[start:end]
first=old_attach.index("  function attach(")
last=old_attach.index('  if(remote?.tagName==="VIDEO")',first)
if "fs-background-call" not in old_attach or "attachGroupMedia(c)" not in old_attach:
    raise SystemExit("Unexpected direct call audio layout")
new_attach=old_attach[:first]+'''  function attach(el,stream){
    if(!el)return;
    // Preserve original front self-preview mirroring; never mirror peer or shared screen.
    if(el.tagName==='VIDEO'){const track=stream?.getVideoTracks?.()[0],own=stream===c.stream,screen=own&&c.extras?.mode==='screen',facing=track?.getSettings?.().facingMode||c.extras?.facing;el.style.transform=own&&!screen&&facing==='user'?'scaleX(-1)':'none';el.style.filter='none';el.style.objectFit='contain';}
    el.muted=true;
    if(el.srcObject!==(stream||null))el.srcObject=stream||null;
    if(stream&&el.tagName==="VIDEO"&&el.paused)el.play?.().catch(()=>{});
  }
  // All visual surfaces are muted before the independent audio sink starts.
  attach(mini,c.extras?.remote==="off"?c.stream:c.remote);
  attach(remote,c.swapped?c.stream:c.remote);
  attach(local,c.swapped?c.remote:c.stream);
  let audio=$("#fs-call-audio-owner");
  if(audio&&audio._fsCall!==c){audio.pause?.();audio.srcObject=null;audio.remove();audio=null;}
  if(c.remote){
    if(!audio){
      audio=document.createElement("audio");audio.id="fs-call-audio-owner";
      audio.autoplay=true;audio.setAttribute?.("playsinline","");
      audio._fsCall=c;document.body.append(audio);
    }
    audio.muted=false;
    if(audio.srcObject!==c.remote)audio.srcObject=c.remote;
    if(audio.paused&&!audio._fsPlayPending){
      audio._fsPlayPending=true;
      Promise.resolve(audio.play()).catch(()=>{}).finally(()=>{audio._fsPlayPending=false;});
    }
  }else if(audio){audio.pause?.();audio.srcObject=null;audio.remove();}
'''+old_attach[last:]
app_source=app_source[:start]+new_attach+app_source[end:]
# Explicit teardown on hangup and lock; do not stop incoming MediaStreamTracks owned by WebRTC here.
cleanup='const fsCallAudio=$("#fs-call-audio-owner");if(fsCallAudio){fsCallAudio.pause?.();fsCallAudio.srcObject=null;fsCallAudio.remove();}'
# Insert inside the existing teardown paths without changing their signaling or PIN behavior.
if app_source.count('syncCallReturnBanner();$("#fs-background-call")?.remove();')!=1:
    raise SystemExit("Unexpected call teardown")
app_source=app_source.replace('syncCallReturnBanner();$("#fs-background-call")?.remove();',
    'syncCallReturnBanner();'+cleanup+'$("#fs-background-call")?.remove();')
# showLock tears down the active call before displaying the calculator.
lock_start=app_source.index("function showLock()")
lock_end=app_source.index("state.call=null;",lock_start)
app_source=app_source[:lock_end]+cleanup+app_source[lock_end:]
# Remove the obsolete direct-call audio-removal branch on chat PiP creation.
app_source=app_source.replace("$('#fs-background-call')?.remove();bindChatPip();","bindChatPip();")
app.write_text(app_source,encoding="utf-8")
# Update the actual production-function tests for the new ownership model, retaining swap,
# stale-stream, media-mode and stats assertions and adding identity checks.
audio_ui_test=root/"tests/stage06-call.test.mjs"
test_source=audio_ui_test.read_text(encoding="utf-8")
test_source=test_source.replace("document={createElement:()=>mk('','AUDIO')}","document={body:app,createElement:()=>mk('','AUDIO')}")
test_source=test_source.replace("assert.equal(r.muted,false);","assert.equal(r.muted,true);assert.equal(f.nodes.get('fs-call-audio-owner').muted,false);")
test_source=test_source.replace("assert.equal(f.nodes.get('remote-video').srcObject,null);","assert.equal(f.nodes.get('remote-video').srcObject,null);assert.equal(f.nodes.has('fs-call-audio-owner'),false);")
needle="test('chat video and background audio have exactly one audible remote owner',"
tstart=test_source.index(needle)
tend=test_source.index("\ntest(",tstart+len(needle))
test_source=test_source[:tstart]+'''test('one persistent audible remote owner survives video and route changes',()=>{
 const f=fixture({page:'chat',extras:{remote:'off',mode:'camera'}});
 f.run();const audio=f.nodes.get('fs-call-audio-owner');
 assert.equal(audio.srcObject,f.state.call.remote);assert.equal(audio.muted,false);
 assert.equal(f.nodes.get('call-mini').muted,true);
 f.state.call.extras.remote='camera';f.run();
 assert.equal(f.nodes.get('fs-call-audio-owner'),audio);
 assert.equal(f.nodes.get('call-mini').muted,true);
 assert.equal(f.nodes.get('call-mini').srcObject,f.state.call.remote);
 f.state.page='call';f.run();assert.equal(f.nodes.get('fs-call-audio-owner'),audio);
 f.state.call.remote=null;f.run();assert.equal(f.nodes.has('fs-call-audio-owner'),false);
});'''+test_source[tend:]
audio_ui_test.write_text(test_source,encoding="utf-8")

# The camera orientation test executes production attachVideo in a Node VM, not a browser.
# Supply the actual DOM operations used by the new audio sink and preserve every orientation check.
presentation_test=root/"tests/call-video-presentation.test.mjs"
replace_once(presentation_test,
    'const context=vm.createContext({state:{call:c,page:\'call\'},isLocked:()=>false,$:s=>nodes[s]});',
    '''const document={
      createElement:tag=>({tagName:tag.toUpperCase(),paused:true,muted:false,srcObject:null,
        play(){this.paused=false;return Promise.resolve();},
        pause(){this.paused=true;},
        remove(){delete nodes["#"+this.id];},
        setAttribute(){} }),
      body:{append(el){nodes["#"+el.id]=el;}}
    };const context=vm.createContext({state:{call:c,page:'call'},isLocked:()=>false,$:s=>nodes[s],document});''')
replace_once(presentation_test,
    'assert.equal(remote.muted,false);c.swapped=true;',
    'assert.equal(remote.muted,true);const sink=nodes["#fs-call-audio-owner"];assert.equal(sink.muted,false);assert.equal(sink.srcObject,peer);assert.equal(sink.paused,false);c.swapped=true;')
replace_once(presentation_test,
    'assert.equal(local.muted,false);c.extras.mode=',
    'assert.equal(local.muted,true);assert.equal(nodes["#fs-call-audio-owner"],sink);assert.equal(sink.srcObject,peer);c.extras.mode=')
replace_once(presentation_test,
    'assert.equal(local.srcObject,stream);});',
    'assert.equal(local.srcObject,stream);assert.equal(nodes["#fs-call-audio-owner"],sink);assert.equal(sink.srcObject,peer);c.remote=null;vm.runInContext("attachVideo()",context);assert.equal(nodes["#fs-call-audio-owner"],undefined);assert.equal(sink.srcObject,null);assert.equal(sink.paused,true);});')

# Native27: receiving a verified call does not require opening the calculator or WebView.
# Preserve the Android notification and server invitation when the user only locks/minimizes.
# Logout, explicit decline, unavailable state and accepted/active call cleanup stay unchanged.
replace_once(activity,
    'if(resumed&&!callAudioActive){stopRingtonePreview();CallAlert.post(MainActivity.this,id,45000,video,false,silent);}',
    'if(!callAudioActive&&!isFinishing()&&!isDestroyed()){stopRingtonePreview();CallAlert.post(MainActivity.this,id,45000,video,true,silent);}')
replace_once(app,
    'cleanup(()=>outgoingRingback.stop());cleanup(()=>callRingtones.stop());cleanup(()=>{if(state.call?.incoming)window.FSNative?.dismissCallRingtone?.(state.call.callId)});',
    '''const retainNativeIncoming=!!(state.call?.incoming&&!state.call.accepting&&state.call.callId&&state.settings?.available!==false&&typeof window.FSNative?.presentIncomingCall==="function");
  cleanup(()=>outgoingRingback.stop());cleanup(()=>callRingtones.stop());cleanup(()=>{if(state.call?.incoming&&!retainNativeIncoming)window.FSNative?.dismissCallRingtone?.(state.call.callId)});''')
replace_once(app,
    'if(state.call){const c=state.call;try{if(state.socket?.readyState===1)state.socket.send(JSON.stringify({type:c.group?"group-call-leave":"hangup",room:c.room.id,...(c.callId?{callId:c.callId}:{})}))}',
    'if(state.call){const c=state.call;try{if(!retainNativeIncoming&&state.socket?.readyState===1)state.socket.send(JSON.stringify({type:c.group?"group-call-leave":"hangup",room:c.room.id,...(c.callId?{callId:c.callId}:{})}))}')
# Existing native notification can be updated to fullscreen without restarting audio.
# FCM may race a foreground WebView notification; retain the same call and original timeout.
replace_once(alert,
    'if(current(c,id))return true; // poll + push must not re-ring the same invitation',
    '''if(current(c,id)){
   if(fullScreen&&visible(c,id)&&canFullScreen(manager))try{
    for(android.service.notification.StatusBarNotification active:manager.getActiveNotifications()){
     if(active.getId()!=11||active.getTag()!=null)continue;
     Notification old=active.getNotification();
     NotificationChannel actual=manager.getNotificationChannel(old.getChannelId());
     if(old.fullScreenIntent==null&&actual!=null&&actual.getImportance()>=NotificationManager.IMPORTANCE_HIGH){
      PendingIntent open=PendingIntent.getActivity(c,0,intent(c,IncomingCallActivity.class,id).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK|Intent.FLAG_ACTIVITY_SINGLE_TOP),PendingIntent.FLAG_IMMUTABLE|PendingIntent.FLAG_UPDATE_CURRENT);
      long left=Math.min(prefs(c).getLong("until",0)-SystemClock.elapsedRealtime(),prefs(c).getLong("wallUntil",0)-System.currentTimeMillis());
      if(left>0)manager.notify(11,Notification.Builder.recoverBuilder(c,old).setOnlyAlertOnce(true).setFullScreenIntent(open,true).setTimeoutAfter(left).build());
     }
     break;
    }
   }catch(RuntimeException e){AudioDiagnostics.event(c,"CALL: fullscreen promotion unavailable "+e.getClass().getSimpleName());}
   return true; // never restart the ringtone or resurrect a dismissed invitation
  }''')
# Explicitly report FCM registration and rejection stages without identifiers or tokens.
replace_once(push,
    'Session before=session(this,false);if(before==null||!before.binding.equals(data.get("binding")))return;',
    'Session before=session(this,false);if(before==null||!before.binding.equals(data.get("binding"))){AudioDiagnostics.event(this,"FCM: no matching enabled device registration");return;}')
# Test the same lock decision in the real generated application, including old bridge, unavailable
# and accepting calls. Verify the foreground bridge no longer drops paused WebView calls.

locked_call_test=root/"tests/native27-locked-call.test.mjs"
locked_call_test.write_text('''import test from "node:test";
import assert from "node:assert/strict";
import vm from "node:vm";
import {readFileSync} from "node:fs";
const src=readFileSync(new URL("../web/app.js",import.meta.url),"utf8");
const lock=src.slice(src.indexOf("function showLock() {"),src.indexOf("async function unlock("));
const policy=lock.match(/const retainNativeIncoming=.*?;/)[0];
const cleanup=lock.match(/cleanup\\(\\(\\)=>\\{if\\(state.call\\?\\.incoming&&!retainNativeIncoming\\).*?\\}\\);/)[0];
const hangup=lock.match(/if\\(!retainNativeIncoming&&state.socket\\?\\.readyState===1\\)state.socket.send\\(JSON.stringify\\(\\{type:c.group\\?"group-call-leave":"hangup".*?\\}\\)\\)/)[0];
test("calculator lock preserves only waiting native invitations while availability is enabled",()=>{
 for(const [available,bridge,incoming,accepting,id,keep] of [
  [true,true,true,false,"id",true],[false,true,true,false,"id",false],
  [true,false,true,false,"id",false],[true,true,true,true,"id",false],
  [true,true,false,false,"id",false],[true,true,true,false,null,false]]){
  const events=[];const call={incoming,accepting,callId:id,room:{id:"room"}};
  const state={call,settings:{available},socket:{readyState:1,send:()=>events.push("hangup")}};
  const native={dismissCallRingtone:()=>events.push("dismiss")};if(bridge)native.presentIncomingCall=()=>{};
  const result=vm.runInNewContext(policy+"\\n"+cleanup+"\\nconst c=state.call;"+hangup+";retainNativeIncoming",{
   state,window:{FSNative:native},cleanup:fn=>fn()});
  assert.equal(result,keep);
  assert.equal(events.includes("hangup"),!keep);
  assert.equal(events.includes("dismiss"),incoming&&!keep);
 }
});
test("native ringing is not dependent on WebView focus; calculator still revokes access",()=>{
 const java=readFileSync(new URL("../android/app/src/main/java/com/fs/mesajlasma/MainActivity.java",import.meta.url),"utf8");
 const call=java.slice(java.indexOf("public void presentIncomingCall("),java.indexOf("public void previewCallRingtone("));
 assert.match(call,/CallAlert\\.post\\(MainActivity.this,id,45000,video,true,silent\\)/);
 assert.doesNotMatch(call,/if\\(resumed&&/);
 assert.match(lock,/access\\.lock\\(\\)/);
 assert.match(lock,/state\\.socket=null/);
});
''',encoding="utf-8")

# Preserve exact pinned base verification and record the candidate source identity.
hashes = root / "FS-FINAL-SHA256.txt"
lines = hashes.read_text(encoding="utf-8").splitlines()
changed = {str(p):p for p in (alert, manifest, service, push, policy, activity, app, media_editor, diagnostics, tone, message_notice, style, dock_test, ringtones, preview_test, channel_test, audio_ui_test, presentation_test, locked_call_test)}
seen = set()
out = []
for line in lines:
    parts = line.split(None, 1)
    if len(parts) == 2:
        name = parts[1].lstrip("*")
        key = name.removeprefix("./")
        if key in changed:
            line = hashlib.sha256(changed[key].read_bytes()).hexdigest() + "  " + name
            seen.add(key)
    out.append(line)
for key,p in changed.items():
    if key not in seen:
        out.append(hashlib.sha256(p.read_bytes()).hexdigest() + "  " + key)
hashes.write_text("\n".join(out)+"\n",encoding="utf-8")
print("Native26 candidate: unified call and message audio center integrated; legacy playback classes not installed.")
