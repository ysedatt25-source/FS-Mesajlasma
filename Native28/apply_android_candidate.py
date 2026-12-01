#!/usr/bin/env python3
"""Integrate isolated Native28 call UI into the exact restored source, fail on drift."""
from pathlib import Path
import hashlib
root=Path(".")
src=Path("/tmp/fs-repository/Native28")
base=root/"android/app/src/main"
java=base/"java/com/fs/mesajlasma"
changed=[]
def replace(path,old,new):
    text=path.read_text(encoding="utf-8")
    if text.count(old)!=1:raise SystemExit("Unexpected source anchor "+str(path)+": "+old)
    path.write_text(text.replace(old,new,1),encoding="utf-8")
    if path not in changed:changed.append(path)
for name in ("LockedCallActivity.java","LockedCallService.java"):
    p=java/name
    if p.exists():raise SystemExit("Unexpected existing "+str(p))
    p.write_bytes((src/name).read_bytes());changed.append(p)
assets=root/"web/locked-call"
assets.mkdir()
for name in ("index.html","call.css","call.mjs","locked-media.mjs"):
    p=assets/name;p.write_bytes((src/name).read_bytes());changed.append(p)
manifest=base/"AndroidManifest.xml"
replace(manifest,"</application>",'''<activity android:name=".LockedCallActivity" android:exported="false" android:excludeFromRecents="true" android:showWhenLocked="true" android:turnScreenOn="true" android:launchMode="singleTop" android:configChanges="keyboardHidden|orientation|screenSize" android:theme="@android:style/Theme.Material.NoActionBar"/>
    <service android:name=".LockedCallService" android:exported="false" android:foregroundServiceType="microphone|camera"/>
  </application>''')
activity=java/"MainActivity.java"
replace(activity,"public class MainActivity extends Activity {",'''public class MainActivity extends Activity {
 private static java.lang.ref.WeakReference<MainActivity> fsCurrent=new java.lang.ref.WeakReference<>(null);
 static void lockForNativeCall(java.util.function.Consumer<Boolean> done){
  MainActivity a=fsCurrent.get();
  if(a==null||a.isFinishing()||a.isDestroyed()){done.accept(true);return;}
  if(a.web==null){done.accept(false);return;}
  a.web.evaluateJavascript("Boolean(window.FSApp?.lockForNativeCall?.())",value->done.accept("true".equals(value)));
 }
''')
replace(activity,"super.onCreate(b);albumExport=","super.onCreate(b);fsCurrent=new java.lang.ref.WeakReference<>(this);albumExport=")
replace(activity,"@Override protected void onDestroy(){","@Override protected void onDestroy(){if(fsCurrent.get()==this)fsCurrent.clear();")
incoming=java/"IncomingCallActivity.java"
replace(incoming,'status=text("Yanıtlamak için güvenli giriş yap",16);','status=text("Yanıtlamak için dokun",16);')
# Keep original OS-keyguard/PIN path as an explicit fallback if the dedicated Activity is unavailable.
replace(incoming,"  KeyguardManager keyguard=getSystemService(KeyguardManager.class);",
'''  try{startActivity(new Intent(this,LockedCallActivity.class).putExtra(CallAlert.ID,selected));finish();return;}catch(android.content.ActivityNotFoundException unavailable){}
  KeyguardManager keyguard=getSystemService(KeyguardManager.class);''')
app=root/"web/app.js"
replace(app,"window.FSApp.pause = ",'''// This is lock-only, never an alternate unlock. Refuse to disrupt an established call.
if(window.FSApp) window.FSApp.lockForNativeCall=()=>{
  if(!bootReady||state.page==="setup"||(state.call&&(!state.call.incoming||state.call.accepting||state.call.started)))return false;
  showLock();return isLocked();
};
window.FSApp.pause = ''')
hashes=root/"FS-FINAL-SHA256.txt"
entries=hashes.read_text(encoding="utf-8").splitlines();pending={str(p):p for p in changed};out=[]
for line in entries:
    parts=line.split(None,1)
    if len(parts)==2:
        key=parts[1].lstrip("*").removeprefix("./")
        if key in pending:line=hashlib.sha256(pending.pop(key).read_bytes()).hexdigest()+"  "+parts[1].lstrip("*")
    out.append(line)
for key,p in pending.items():out.append(hashlib.sha256(p.read_bytes()).hexdigest()+"  "+key)
hashes.write_text("\n".join(out)+"\n",encoding="utf-8")
print("Native28: isolated incoming-call Android Activity, foreground service and scoped media controller installed in candidate only.")
