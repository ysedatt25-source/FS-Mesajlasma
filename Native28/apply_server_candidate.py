#!/usr/bin/env python3
"""Stage the call-only server endpoint after the pinned Native27 sources are restored.
Feature disabled on production unless explicitly enabled after Android integration."""
from pathlib import Path
import hashlib
root=Path(".")
src=Path("/tmp/fs-repository/Native28")
server=root/"server/app.py"
changed=[]
for name in ("locked_call_policy.py","locked_call_transport.py"):
    target=root/"server"/name
    if target.exists():raise SystemExit("Unexpected existing "+str(target))
    target.write_bytes((src/name).read_bytes())
    changed.append(target)
test=root/"tests/test_native28_locked_call_api.py"
if test.exists():raise SystemExit("Unexpected existing integration test")
test.write_bytes((src/test.name).read_bytes());changed.append(test)
s=server.read_text(encoding="utf-8")
def replace(old,new):
    global s
    if s.count(old)!=1:raise SystemExit("Unexpected server anchor: "+old)
    s=s.replace(old,new,1)
replace("if origin and origin not in allowed and origin != f'{request.scheme}://{request.host}':",
        "if origin and origin not in allowed and origin != f'{request.scheme}://{request.host}' and not (origin=='https://fs-locked-call.invalid' and request.path=='/api/calls/locked-socket' and os.environ.get('FS_LOCKED_CALLS')=='1'):")
replace("    async def emit(self,user,event):\n",
        """    async def emit(self,user,event):
        locked=getattr(self,'locked_call_hub',None)
        if locked is not None:await locked.emit(user,event)
""")
replace("            if not s.sockets[u] and s.calls.get(u):",
        "            if not s.sockets[u] and not locked_call_attached(s,u) and s.calls.get(u):")
replace("if not s.sockets[u] and current and current['id']==call_id",
        "if not s.sockets[u] and not locked_call_attached(s,u) and current and current['id']==call_id")
replace("async def socket(request):\n",
        """def locked_call_attached(s,u):
    hub=getattr(s,'locked_call_hub',None)
    return bool(hub and hub.attached(u))

async def socket(request):
""")
replace("    app.router.add_get('/api/push/ringing',push_ringing)\n",
        """    app.router.add_get('/api/push/ringing',push_ringing)
    if os.environ.get('FS_LOCKED_CALLS')=='1':
        from locked_call_transport import install_locked_calls
        install_locked_calls(app,push_session=push_session,ringing=ringing_call,blocked=blocked,now=now,rate=rate,config=config)
""")
server.write_text(s,encoding="utf-8")
compile(s,str(server),"exec")
changed.append(server)
hashes=root/"FS-FINAL-SHA256.txt"
entries=hashes.read_text(encoding="utf-8").splitlines()
pending={str(p):p for p in changed}
out=[]
for line in entries:
    parts=line.split(None,1)
    if len(parts)==2:
        key=parts[1].lstrip("*").removeprefix("./")
        if key in pending:
            line=hashlib.sha256(pending.pop(key).read_bytes()).hexdigest()+"  "+parts[1].lstrip("*")
    out.append(line)
for key,p in pending.items():
    out.append(hashlib.sha256(p.read_bytes()).hexdigest()+"  "+key)
hashes.write_text("\n".join(out)+"\n",encoding="utf-8")
print("Native28: staged direct call-only server transport (FS_LOCKED_CALLS opt-in; no production activation)")
