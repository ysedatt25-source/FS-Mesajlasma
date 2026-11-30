import {LockedMedia} from './locked-media.mjs';
const el=id=>document.getElementById(id);
const status=t=>{el('status').textContent=t;};
let call;
const finish=error=>{if(error)status(error);window.FSCall.finishCall(error||'');};
try{
  const raw=window.FSCall.takeConfig();const config=JSON.parse(raw);
  el('camera').hidden=!config.video;el('local').hidden=!config.video;el('remote').hidden=!config.video;
  if(typeof config.name==='string'&&config.name)document.querySelector('h1').textContent=config.name;
  let speaker=!!config.video;el('speaker').setAttribute('aria-pressed',String(speaker));
  call=new LockedMedia(config,{socket:url=>new WebSocket(url),media:constraints=>navigator.mediaDevices.getUserMedia(constraints),peer:options=>new RTCPeerConnection(options),stream:()=>new MediaStream(),
    local:stream=>{el('local').srcObject=stream;},
    remote:stream=>{const v=el('remote'),a=el('remote-audio');if(v.srcObject!==stream)v.srcObject=stream;if(a.srcObject!==stream)a.srcObject=stream;v.hidden=stream.getVideoTracks().length===0;v.muted=true;if(a.paused)a.play().catch(()=>{});if(!v.hidden&&v.paused)v.play().catch(()=>{});},
    accepted:()=>window.FSCall.accepted(),status,closed:finish});
  el('mic').onclick=()=>{const enabled=call.toggle('audio');if(enabled!==null)el('mic').textContent=enabled?'Mikrofon':'Mikrofon kapalı';};
  el('camera').onclick=()=>{const enabled=call.toggle('video');if(enabled!==null){el('camera').textContent=enabled?'Kamera':'Kamera kapalı';el('local').hidden=!enabled;}};
  el('speaker').onclick=()=>{speaker=!speaker;window.FSCall.speaker(speaker);el('speaker').setAttribute('aria-pressed',String(speaker));};
  el('end').onclick=()=>call.close();window.addEventListener('pagehide',()=>call.close());call.start();
}catch(error){finish('Görüşme başlatılamadı.');}
