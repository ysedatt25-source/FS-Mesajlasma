#!/usr/bin/env python3
"""Verify actual browser media playback survives direct-call screen replacement.
Synthetic audio verifies DOM/audio continuity, not Android hardware or network quality.
"""
from pathlib import Path
import os
from playwright.sync_api import sync_playwright

source=Path("web/app.js").read_text(encoding="utf-8")
code=source[source.index("function attachVideo() {"):source.index("function callElapsedLabel(")]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=os.environ.get("FS_CHROMIUM"),args=["--no-sandbox","--autoplay-policy=no-user-gesture-required"])
    page=b.new_page()
    page.set_content('<div id="app"></div>')
    page.evaluate("""async()=> {
      const $=s=>document.querySelector(s),app=$('#app'),state={page:'call',call:null};
      const isLocked=()=>false;
      """+code+"""
      const ctx=new AudioContext(),dest=ctx.createMediaStreamDestination(),osc=ctx.createOscillator();
      osc.connect(dest);osc.start();await ctx.resume();
      const remote=dest.stream, c={remote,stream:null,swapped:false,extras:{remote:'camera',mode:'off'}};
      state.call=c;
      window.draw=(route)=>{
        state.page=route;
        app.innerHTML=route==='call'?'<audio id="remote-video" autoplay></audio>':route==='chat'?'<video id="call-mini" autoplay playsinline></video>':'<p>Home</p>';
        attachVideo();
      };
      window.draw('call');
      window.sink=$('#fs-call-audio-owner');
      window.remote=remote;
      window.finish=()=>{c.remote=null;attachVideo();osc.stop();return ctx.close()};
    }""")
    page.wait_for_function("!sink.paused && sink.currentTime > .05")
    start=page.evaluate("sink.currentTime")
    for route in ["chat","home","call","chat","call"]:
        page.evaluate("route=>draw(route)",route)
        assert page.evaluate("document.querySelector('#fs-call-audio-owner')===sink && sink.srcObject===remote && !sink.paused && !sink.muted")
        assert page.evaluate("[...document.querySelectorAll('#app audio,#app video')].every(x=>x.muted)")
    page.wait_for_function("t=>sink.currentTime>t+.1",arg=start)
    page.evaluate("finish()")
    assert page.locator("#fs-call-audio-owner").count()==0
    assert page.evaluate("sink.paused && sink.srcObject===null")
    print("PASS actual Chromium media element continues across call/chat/home renders; explicit teardown")
    b.close()
