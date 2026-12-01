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
    if(AudioFeedbackPolicy.stopCall("new","old",true))throw new AssertionError("stale stop killed newer call");
    if(!AudioFeedbackPolicy.stopCall("new","new",true))throw new AssertionError("explicit stop failed");
    if(!AudioFeedbackPolicy.stopCall("new","old",false))throw new AssertionError("expired call not released");
    if(AudioFeedbackPolicy.stopCall("","old",false))throw new AssertionError("empty call stopped");
    System.out.println("PASS shared audio policy matrix and call-stop lifecycle");
  }
}""")
    subprocess.run(["javac","-d",td,str(root/"AudioFeedbackPolicy.java"),str(harness)],check=True)
    subprocess.run(["java","-cp",td,"com.fs.mesajlasma.AudioPolicyTest"],check=True)
    center=(root/"AudioCenter.java").read_text(encoding="utf-8")
    assert not (root/"NativeCallRingService.java").exists()
    assert not (root/"MessageSendFeedback.java").exists()
    for name in ("CallAlert.java","MainActivity.java","MessageNotice.java"):
        assert "AudioCenter." in (root/name).read_text(encoding="utf-8"), name
    assert center.count("new MediaPlayer()")==1, "multiple audio player owners"
    assert "CallAlertReceipt.send(this,id,\"alerted\")" in center
    assert "CallAlertReceipt.send(c,id,\"displayed\")" in (root/"CallAlert.java").read_text(encoding="utf-8")
    assert "AudioCenter.stopCall" in (root/"CallAlert.java").read_text(encoding="utf-8")
    # Ensure the removed feature cannot be reached by JavaScript, the bridge,
    # the native audio service, or the diagnostics UI, and ships no tone asset.
    app=Path("web/app.js").read_text(encoding="utf-8")
    activity=(root/"MainActivity.java").read_text(encoding="utf-8")
    diagnostics=(root/"AudioDiagnostics.java").read_text(encoding="utf-8")
    for name in ("fsSentFeedbackHistory","fsSentFeedback","messageSendSound"):
        assert name not in app, name
    assert "messageSendSound" not in activity
    assert "AudioCenter.sent" not in activity+diagnostics
    assert "Mesaj sesini dene" not in diagnostics
    assert "static void sent(" not in center
    assert "fs_message_sent" not in center
    assert "owner==SENT" not in center
    assert not (Path("android/app/src/main/res/raw")/"fs_message_sent.wav").exists()
    # Actual send success cache update and call/preview/notification paths remain.
    assert "assertEpoch(epoch);state.cache.set(id, { ...record, payload });" in app
    assert "AudioCenter.preview(this,id)" in activity
    assert "AudioCenter.stopPreview()" in activity
    assert "if(vibrate)buzz(this)" in center
    assert "static void messageNotice(" in center
    assert 'manager(c).notify(tag,number,notice)' in center
    assert "showAudioDiagnostics" in activity
    print("PASS send-sound feature absent; call audio, preview, vibration and incoming notification wiring retained")
