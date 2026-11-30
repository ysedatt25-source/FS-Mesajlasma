#!/usr/bin/env python3
from pathlib import Path
import subprocess
import tempfile

root=Path("android/app/src/main/java/com/fs/mesajlasma")
with tempfile.TemporaryDirectory() as td:
    tmp=Path(td)
    harness=tmp/"AudioPolicyTest.java"
    harness.write_text("""package com.fs.mesajlasma;
public final class AudioPolicyTest {
  public static void main(String[] args) {
    for(int mode=0;mode<=2;mode++)
      for(int volume=0;volume<=5;volume++)
        for(boolean dnd:new boolean[]{false,true})
          for(boolean enabled:new boolean[]{false,true}) {
            boolean sound=mode==2&&volume>0&&dnd&&enabled;
            boolean vibrate=mode!=0&&dnd&&enabled;
            if(AudioFeedbackPolicy.sound(mode,volume,dnd,enabled)!=sound)throw new AssertionError("sound");
            if(AudioFeedbackPolicy.vibration(mode,dnd,enabled)!=vibrate)throw new AssertionError("vibration");
          }
    System.out.println("PASS shared audio policy matrix");
  }
}""")
    subprocess.run(["javac","-d",td,str(root/"AudioFeedbackPolicy.java"),str(harness)],check=True)
    subprocess.run(["java","-cp",td,"com.fs.mesajlasma.AudioPolicyTest"],check=True)
    app=Path("web/app.js").read_text(encoding="utf-8")
    start=app.index("  if(response.status===201 && String(options.method")
    end=app.index("  return data;",start)
    hook=app[start:end]
    js=tmp/"send-test.cjs"
    js.write_text("let count=0;const window={FSNative:{messageSendSound:()=>count++}},document={hidden:false},state={page:'chat'};function run(response,options,path){\n"+hook+"""
}
const assert=require('node:assert/strict');
run({status:201},{method:'POST'},'/rooms/r/messages');assert.equal(count,1);
for(const status of [200,204,400,500])run({status},{method:'POST'},'/rooms/r/messages');
run({status:201},{method:'GET'},'/rooms/r/messages');
run({status:201},{method:'POST'},'/rooms/r/messages/batch-delete');
document.hidden=true;run({status:201},{method:'POST'},'/rooms/r/messages');
document.hidden=false;state.page='home';run({status:201},{method:'POST'},'/rooms/r/messages');
assert.equal(count,1);console.log('PASS message acknowledgement routing');
""")
    subprocess.run(["node",str(js)],check=True)
