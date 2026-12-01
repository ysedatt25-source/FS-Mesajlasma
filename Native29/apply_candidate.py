#!/usr/bin/env python3
"""Native29: incoming notification delivery without full-screen permission.
Apply only after verified Native28 source restoration."""
from pathlib import Path
import hashlib
import re
root=Path(".")
java=root/"android/app/src/main/java/com/fs/mesajlasma"
alert=java/"CallAlert.java"
push=root/"android/app/src/push/java/com/fs/mesajlasma/FirebasePush.java"
diag=java/"AudioDiagnostics.java"
changes={}
def edit(path,old,new):
    s=path.read_text(encoding="utf-8")
    if s.count(old)!=1:raise SystemExit("Unexpected Native29 anchor: "+str(path)+": "+old)
    path.write_text(s.replace(old,new,1),encoding="utf-8")
    changes[str(path)]=path

# CallStyle posted via NotificationManager.notify before startForeground is illegal
# without an eligible full-screen intent. Use normal call category/actions then.
edit(alert,
    'if(Build.VERSION.SDK_INT>=31){Person.Builder who=',
    '''boolean fullScreenEligible=fullScreen&&selected.getImportance()>=NotificationManager.IMPORTANCE_HIGH&&canFullScreen(manager);
   AudioDiagnostics.event(c,fullScreenEligible?"CALL: full-screen eligible":"CALL: standard incoming notice; full-screen unavailable");
   if(Build.VERSION.SDK_INT>=31&&fullScreenEligible){Person.Builder who=''')
edit(alert,
    'if(fullScreen&&selected.getImportance()>=NotificationManager.IMPORTANCE_HIGH&&canFullScreen(manager))builder.setFullScreenIntent(open,true);',
    'if(fullScreenEligible)builder.setFullScreenIntent(open,true);')

# Preserve authenticated pending call and explicit unavailable/decline checks.
# Capture exact exception category at the existing notification construction failure boundary.
s=alert.read_text(encoding="utf-8")
start=s.index('try{Notification notification=builder.build();')
end=s.index('static synchronized void dismiss(',start)
chunk=s[start:end]
pattern=r'catch\s*\((?:RuntimeException|Exception)\s+(\w+)\)\s*\{\s*clear\(c\);\s*return false;\s*\}'
match=re.search(pattern,chunk)
if match is None:raise SystemExit("Unexpected CallAlert posting failure boundary")
error=match.group(1)
replacement='catch(RuntimeException '+error+'){AudioDiagnostics.event(c,"CALL: notification post failed "+'+error+'.getClass().getSimpleName());clear(c);return false;}'
s=s[:start]+chunk[:match.start()]+replacement+chunk[match.end():]+s[end:]
alert.write_text(s,encoding="utf-8");changes[str(alert)]=alert

# Distinguish a normal refresh after hangup from an initial wake with no live invitation.
edit(push,
    'AudioDiagnostics.event(this,call==null?"FCM: verified call absent":"FCM: verified call snapshot received");',
    'AudioDiagnostics.event(this,call==null?"FCM: verified call absent; kind="+kind:"FCM: verified call snapshot received; kind="+kind+" remainingMs="+call.optLong("remainingMs",0));')
edit(push,
    'catch(IOException temporary){',
    'catch(IOException temporary){AudioDiagnostics.event(this,"FCM: verified fetch failed "+temporary.getClass().getSimpleName()+" kind="+kind);')
edit(push,
    'synchronized(SecretStore.class){if(!allowed(this,"available")||!before.same(session(this,false)))return;',
    'synchronized(SecretStore.class){if(!allowed(this,"available")||!before.same(session(this,false))){AudioDiagnostics.event(this,"FCM: availability or device session changed during fetch");return;}')
edit(diag,'FS ses tanılama / Native26','FS ses tanılama / Native29')
# Existing source hash manifest must cover every changed byte.
hashes=root/"FS-FINAL-SHA256.txt"
out=[]
for line in hashes.read_text(encoding="utf-8").splitlines():
    parts=line.split(None,1)
    if len(parts)==2:
        key=parts[1].lstrip("*").removeprefix("./")
        if key in changes:line=hashlib.sha256(changes.pop(key).read_bytes()).hexdigest()+"  "+parts[1].lstrip("*")
    out.append(line)
for key,p in changes.items():out.append(hashlib.sha256(p.read_bytes()).hexdigest()+"  "+key)
hashes.write_text("\n".join(out)+"\n",encoding="utf-8")
print("Native29: permission-aware ordinary incoming notification fallback, exact rejection diagnostics.")
