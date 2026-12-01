#!/usr/bin/env python3
"""Native30 background transport candidate. Preserve authenticated ringing and expiry."""
from pathlib import Path
import hashlib
root=Path(".")
changes={}
def edit(p,old,new):
    s=p.read_text(encoding="utf-8")
    if s.count(old)!=1:raise SystemExit("Unexpected Native30 anchor "+str(p)+": "+old)
    p.write_text(s.replace(old,new,1),encoding="utf-8");changes[str(p)]=p

p=root/"server/push_calls.py"
# Only actual user-facing alerts are urgent; reconciliation alone is not.
edit(p,"android=self.messaging.AndroidConfig(priority='high',ttl=", "android=self.messaging.AndroidConfig(priority='normal' if data['kind']=='call-refresh-v1' else 'high',ttl=")
edit(p,"            except Exception:continue # Never log provider tokens or payload.",'''            except Exception as exc:
                if kind in ('call-wakeup-v1','call-refresh-v1'):
                    print('FS push transport error kind='+kind+' class='+type(exc).__name__,flush=True)
                continue # Never log provider tokens or payload.
            if kind in ('call-wakeup-v1','call-refresh-v1'):
                print('FS push transport result kind='+kind+' accepted='+str(ok is not False),flush=True)''')
edit(p,"        for row in rows[:8]:","        if kind=='call-wakeup-v1':print('FS call wake registrations='+str(min(8,len(rows))),flush=True)\n        for row in rows[:8]:")
edit(p,"        if self.queue.full():return # Existing authenticated long poll remains authoritative.","        if self.queue.full():\n            print('FS call wake queue full',flush=True);return # Existing authenticated long poll remains authoritative.")
# Retry job remains authenticated and bounded by live snapshot, rather than creating calls.
j=root/"android/app/src/push/java/com/fs/mesajlasma/FirebasePush.java"
edit(j,'AudioDiagnostics.event(this,"FCM: raw call push arrived; priority="+msg.getPriority());','AudioDiagnostics.event(this,"FCM: raw call push arrived; kind="+fsDiagKind+" priority="+msg.getPriority()+" original="+msg.getOriginalPriority());')
# The exact prior source uses two leading spaces at this boundary.
edit(j,'  }catch(Exception ignored){} // never bypass PIN; poll and ordinary app launch still work.','  }catch(Exception failure){AudioDiagnostics.event(this,"FCM: receiver error "+failure.getClass().getSimpleName());} // never bypass PIN; poll and ordinary app launch still work.')
w=root/"android/app/src/push/java/com/fs/mesajlasma/CallWakeWorker.java"
edit(w,'  Context c=getApplicationContext();String binding=', '  Context c=getApplicationContext();AudioDiagnostics.event(c,"FCM: wake retry started");String binding=')
edit(w,'    CallAlert.post(c,call.optString("callId"),call.optLong("remainingMs",0),call.optBoolean("video",false),true,call.optBoolean("silent",false));','    boolean posted=CallAlert.post(c,call.optString("callId"),call.optLong("remainingMs",0),call.optBoolean("video",false),true,call.optBoolean("silent",false));AudioDiagnostics.event(c,posted?"FCM: wake retry alert accepted":"FCM: wake retry alert rejected");')
d=root/"android/app/src/main/java/com/fs/mesajlasma/AudioDiagnostics.java"
edit(d,"FS ses tanılama / Native29","FS ses tanılama / Native30")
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
print("Native30: urgent visible call priority and privacy-safe transport diagnostics.")
