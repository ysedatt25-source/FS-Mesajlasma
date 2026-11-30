#!/usr/bin/env python3
"""Apply the Native23 ringing candidate after the pinned Native22 source is verified.
Abort on any unexpected source shape; do not overwrite unrelated changes."""
from pathlib import Path
import hashlib
import re
root = Path(".")
base = root / "android/app/src/main"
alert = base / "java/com/fs/mesajlasma/CallAlert.java"
manifest = base / "AndroidManifest.xml"
service = base / "java/com/fs/mesajlasma/NativeCallRingService.java"
def replace_once(path, old, new):
    s = path.read_text(encoding="utf-8")
    if s.count(old) != 1:
        raise SystemExit(f"Unexpected source anchor in {path}: {old}")
    path.write_text(s.replace(old, new, 1), encoding="utf-8")
replace_once(alert, "manager.notify(11,notification);",
    "if(!NativeCallRingService.offer(c,id,remaining,selected,notification))manager.notify(11,notification);")
replace_once(manifest, "<application", '<uses-permission android:name="android.permission.FOREGROUND_SERVICE_SPECIAL_USE"/>\n  <application')
replace_once(manifest, "</application>", '''<service android:name=".NativeCallRingService" android:exported="false" android:foregroundServiceType="specialUse">
    <property android:name="android.app.PROPERTY_SPECIAL_USE_FGS_SUBTYPE" android:value="Incoming VoIP ringing until answer, decline or timeout"/>
  </service>
  </application>''')
if service.exists():
    raise SystemExit("Unexpected existing NativeCallRingService")
service.write_bytes(Path("/tmp/fs-repository/Native23/NativeCallRingService.java").read_bytes())
# Trace failure boundaries without logging account, token, call ID or caller data.
push = root / "android/app/src/push/java/com/fs/mesajlasma/FirebasePush.java"
replace_once(push, '   JSONObject call=result.optJSONObject("ringing");',
    '   JSONObject call=result.optJSONObject("ringing"); android.util.Log.i("FSCallRing",call==null?"verified call absent":"verified call snapshot received");')
replace_once(push, '    CallAlert.post(this,call.optString("callId"),call.optLong("remainingMs",0),call.optBoolean("video",false),true,call.optBoolean("silent",false));}',
    '    boolean posted=CallAlert.post(this,call.optString("callId"),call.optLong("remainingMs",0),call.optBoolean("video",false),true,call.optBoolean("silent",false));android.util.Log.i("FSCallRing",posted?"call alert accepted":"call alert rejected");}')

# Native24: install the shared audio policy and Android send feedback.
java_dir = base / "java/com/fs/mesajlasma"
policy = java_dir / "AudioFeedbackPolicy.java"
feedback = java_dir / "MessageSendFeedback.java"
for target in (policy, feedback):
    if target.exists():
        raise SystemExit(f"Unexpected existing {target}")
    target.write_bytes((Path("/tmp/fs-repository/Native24") / target.name).read_bytes())
activity = java_dir / "MainActivity.java"
replace_once(activity,
    '@JavascriptInterface public void visibleMessageRoom(String room){MessageNotice.visibleRoom(room);}',
    '''@JavascriptInterface public void visibleMessageRoom(String room){MessageNotice.visibleRoom(room);}
  @JavascriptInterface public void messageSendSound(){runOnUiThread(()->{if(hasWindowFocus()&&!isFinishing())MessageSendFeedback.play(MainActivity.this);});}''')
app = root / "web/app.js"
# Only a newly created message (HTTP 201), never a failed request, GET, edit,
# reaction update endpoint, or duplicate acknowledgement (HTTP 200).
# Keep the hook inside the API's already validated session boundary.
old = '  checkRequest();\n  return data;\n}\nasync function keyFor(peer)'
new = '''  checkRequest();
  if(response.status===201 && String(options.method||"GET").toUpperCase()==="POST"
      && /^\\/rooms\\/[^/?]+\\/messages$/.test(path) && !document.hidden && state.page==="chat"){
    try{window.FSNative?.messageSendSound?.();}catch{}
  }
  return data;
}
async function keyFor(peer)'''
replace_once(app, old, new)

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

# Preserve exact pinned base verification and record the candidate source identity.
hashes = root / "FS-FINAL-SHA256.txt"
lines = hashes.read_text(encoding="utf-8").splitlines()
changed = {str(p):p for p in (alert, manifest, service, push, policy, feedback, activity, app, media_editor)}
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
print("Native24 candidate: shared sound policy, call lifecycle and message acknowledgement integrated.")
