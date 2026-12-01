/* Dedicated call-only WebRTC controller. No account/session API, chat or storage. */
export class LockedMedia {
  constructor(config, deps) {
    if(!config||typeof config.room!=='string'||typeof config.callId!=='string'||typeof config.ticket!=='string'||!Array.isArray(config.iceServers)||new URL(config.socket).protocol!=='wss:')throw Error('Geçersiz çağrı');
    this.config={...config};this.d=deps;this.dead=false;this.ready=false;this.accepted=false;this.pending=[];this.serial=Promise.resolve();this.recovery=null;this.deadline=null;
  }
  start(){
    if(this.dead||this.ws)return;
    const ws=this.ws=this.d.socket(this.config.socket);
    ws.onopen=()=>{if(this.dead)return;const ticket=this.config.ticket;delete this.config.ticket;ws.send(JSON.stringify({ticket}));};
    ws.onmessage=e=>{let x;try{x=JSON.parse(e.data)}catch{return;}if(!x||x.room!==this.config.room||x.callId!==this.config.callId)return;
      if(x.type==='hangup'||x.type==='call-rejected'){this.close(false);return;}
      this.serial=this.serial.then(()=>this.receive(x)).catch(()=>this.fail('Görüşme bağlantısı kurulamadı.'));
    };
    ws.onclose=()=>{if(!this.dead)this.fail('Bağlantı kesildi.');};ws.onerror=()=>{if(!this.dead)this.fail('Bağlantı kurulamadı.');};
    this.deadline=setTimeout(()=>{if(!this.accepted)this.fail('Çağrı artık yanıtlanamıyor.');},20000);
  }
  send(type,data={}){
    if(this.dead||this.ws?.readyState!==1)return false;
    this.ws.send(JSON.stringify({type,room:this.config.room,callId:this.config.callId,...data}));return true;
  }
  async receive(x){
    if(this.dead)return;
    if(x.type==='ready'&&!this.ready){
      this.ready=true;
      const stream=await this.d.media({audio:{echoCancellation:true,noiseSuppression:true,autoGainControl:true,channelCount:1},video:this.config.video?{facingMode:{ideal:'user'},width:{ideal:1280},height:{ideal:720}}:false});
      if(this.dead){stream.getTracks().forEach(t=>t.stop());return;}
      this.stream=stream;this.d.local(stream);
      const pc=this.pc=this.d.peer({iceServers:this.config.iceServers});
      this.remote=this.d.stream();
      pc.ontrack=e=>{if(this.dead)return;if(!this.remote.getTracks().some(t=>t.id===e.track.id))this.remote.addTrack(e.track);this.d.remote(this.remote);};
      pc.onicecandidate=e=>{if(e.candidate&&this.accepted)this.send('ice',{candidate:e.candidate.toJSON()});};
      pc.onconnectionstatechange=()=>{if(this.dead)return;if(pc.connectionState==='connected'){this.stopRecovery();this.d.status('Bağlandı');}else if(pc.connectionState==='disconnected'||pc.connectionState==='failed'){this.d.status('Yeniden bağlanıyor…');this.startRecovery();}else if(pc.connectionState==='closed')this.close(false);};
      for(const t of stream.getTracks())pc.addTrack(t,stream);
      if(!this.send('accepted'))this.fail('Çağrı artık yanıtlanamıyor.');
      return;
    }
    if(x.type==='accepted'&&this.ready&&!this.accepted&&this.pc){this.accepted=true;clearTimeout(this.deadline);this.d.accepted();this.d.status('Bağlanıyor…');return;}
    if(!this.accepted||!this.pc)return;
    if(x.type==='offer'){
      const description=x.description;if(description?.type!=='offer'||typeof description.sdp!=='string'||description.sdp.length>100000)return;
      const pc=this.pc;
      if(pc.remoteDescription?.sdp===description.sdp&&pc.localDescription?.type==='answer'){this.send('answer',{description:pc.localDescription});return;}
      if(pc.signalingState!=='stable')return;
      await pc.setRemoteDescription(description);if(this.dead)return;
      for(const t of pc.getTransceivers?.()||[])if(!this.config.video&&t.receiver?.track?.kind==='video'&&t.direction==='recvonly')t.direction='sendrecv';
      const queued=this.pending.splice(0);for(const candidate of queued){if(this.dead)return;try{await pc.addIceCandidate(candidate);}catch{if(this.pending.length<128)this.pending.push(candidate);}}
      const answer=await pc.createAnswer();if(this.dead)return;await pc.setLocalDescription(answer);if(this.dead)return;
      this.send('answer',{description:pc.localDescription||answer});return;
    }
    if(x.type==='ice'&&x.candidate&&typeof x.candidate.candidate==='string'&&x.candidate.candidate.length<=8192){
      if(this.pc.remoteDescription){try{await this.pc.addIceCandidate(x.candidate);return;}catch{}}
      if(this.pending.length<128)this.pending.push(x.candidate);
    }
  }
  startRecovery(){if(this.recovery||!this.accepted)return;const start=Date.now();this.recovery=setInterval(()=>{if(this.dead||this.pc?.connectionState==='connected'){this.stopRecovery();return;}if(Date.now()-start>25000){this.fail('Görüşme bağlantısı kesildi.');return;}this.send('restart-request');},4000);}
  stopRecovery(){clearInterval(this.recovery);this.recovery=null;}
  toggle(kind){const tracks=kind==='audio'?this.stream?.getAudioTracks():this.stream?.getVideoTracks();if(!tracks?.length)return null;const enabled=!tracks.some(t=>t.enabled);for(const t of tracks)t.enabled=enabled;return enabled;}
  fail(text){if(this.dead)return;this.d.status(text);this.close(false,text);}
  close(send=true,error=''){
    if(this.dead)return;if(send&&this.ready)this.send('hangup');this.dead=true;clearTimeout(this.deadline);this.stopRecovery();
    this.pending=[];delete this.config.ticket;
    try{this.pc?.close();}catch{}for(const t of this.stream?.getTracks()||[])t.stop();for(const t of this.remote?.getTracks()||[])t.stop();
    try{this.ws?.close();}catch{}this.d.closed(error);
  }
}
