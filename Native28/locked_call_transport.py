"""Isolated direct incoming-call signaling; no chat/account WebSocket access."""
import asyncio
import json
import time
from aiohttp import web, WSMsgType
from locked_call_policy import Tickets

class LockedCallHub:
    def __init__(self, *, store, ringing, blocked, now):
        self.store, self.ringing, self.blocked, self.now = store, ringing, blocked, now
        self.tickets = Tickets()
        self.clients = {}

    def active(self, g):
        s = self.store
        c = s.calls.get(g.user)
        if not c or c.get('id') != g.call_id or c.get('room') != g.room or c.get('initiator') != g.peer or c.get('peer') != g.peer:
            return False
        if not s.one('SELECT 1 FROM sessions WHERE token=? AND user=? AND expires>?', (g.session_hash, g.user, self.now())):
            return False
        if not g.binding or not s.one('SELECT 1 FROM push_registrations WHERE session_id=? AND binding=?', (g.session_hash,g.binding)):
            return False
        if self.blocked(s, g.user, g.peer):
            return False
        row = s.one('SELECT connected,ended FROM calls WHERE id=?', (g.call_id,))
        return bool(row and row['ended'] is None)

    def attached(self, user):
        item = self.clients.get(user)
        return bool(item and not item[1].closed and self.active(item[0]))

    def matches_ringing(self, g):
        c = self.ringing(self.store, g.user)
        return bool(c and c['callId'] == g.call_id and c['room'] == g.room and c['from'] == g.peer)

    async def emit(self, user, event):
        item = self.clients.get(user)
        if not item:
            return
        g, ws = item
        frame = g.outbound(event)
        if not frame:
            return
        if frame['type'] not in ('hangup', 'call-rejected') and not self.active(g):
            return
        if not self.store.one('SELECT 1 FROM sessions WHERE token=? AND user=? AND expires>?', (g.session_hash, g.user, self.now())):
            await ws.close(code=4001); return
        try:
            await ws.send_json(frame)
        except (ConnectionError, RuntimeError):
            await ws.close()

    async def end(self, g, status='ended'):
        s = self.store
        c = s.calls.get(g.user)
        if not c or c.get('id') != g.call_id or c.get('room') != g.room:
            return
        s.calls.pop(g.user, None)
        other = s.calls.get(g.peer)
        if other and other.get('id') == g.call_id:
            s.calls.pop(g.peer, None)
        s.run('UPDATE calls SET ended=?,status=? WHERE id=? AND ended IS NULL', (self.now(), status, g.call_id))
        await s.broadcast(g.room, {'type': 'hangup', 'room': g.room, 'callId': g.call_id, 'from': g.user})

    async def socket(self, request):
        ws = web.WebSocketResponse(heartbeat=15, max_msg_size=150000)
        await ws.prepare(request)
        g = None; owned = False; accepted = False; last_restart = -1000.0
        try:
            first = await asyncio.wait_for(ws.receive_json(), 8)
            if not isinstance(first, dict) or set(first) != {'ticket'}:
                await ws.close(code=4001); return ws
            g = self.tickets.consume(first['ticket'])
            if not g or not self.active(g) or not self.matches_ringing(g) or self.attached(g.user):
                await ws.close(code=4001); return ws
            self.clients[g.user] = (g, ws); owned = True
            await ws.send_json({'type': 'ready', 'room': g.room, 'callId': g.call_id})
            deadline = time.monotonic() + 15
            while not ws.closed:
                if not self.active(g): break
                if not accepted and (time.monotonic() >= deadline or not self.matches_ringing(g)): break
                try:
                    msg = await ws.receive(timeout=1)
                except asyncio.TimeoutError:
                    continue
                if msg.type in (WSMsgType.CLOSE, WSMsgType.CLOSED, WSMsgType.ERROR): break
                if msg.type != WSMsgType.TEXT: continue
                try: frame = g.inbound(json.loads(msg.data))
                except (ValueError, TypeError): continue
                if not frame or not self.active(g): continue
                kind = frame['type']
                if kind == 'accepted':
                    if accepted or not self.matches_ringing(g): continue
                    self.store.run("UPDATE calls SET connected=?,status='connected' WHERE id=? AND connected IS NULL AND ended IS NULL", (self.now(), g.call_id))
                    accepted = True
                    await ws.send_json({'type':'accepted','room':g.room,'callId':g.call_id})
                    await self.store.broadcast(g.room, {**frame, 'from': g.user})
                elif kind in ('hangup', 'call-rejected'):
                    if accepted or self.matches_ringing(g): await self.end(g, 'rejected' if kind == 'call-rejected' else 'ended')
                    break
                elif accepted:
                    if kind == 'restart-request':
                        stamp=time.monotonic()
                        if stamp-last_restart<2: continue
                        last_restart=stamp
                    await self.store.emit(g.peer, {**frame, 'from': g.user})
        except (asyncio.TimeoutError, ValueError, TypeError, ConnectionError, RuntimeError):
            pass
        finally:
            if owned and self.clients.get(g.user) == (g, ws):
                self.clients.pop(g.user, None)
                if accepted: await self.end(g, 'disconnected')
            if not ws.closed: await ws.close()
        return ws

def install_locked_calls(app, *, push_session, ringing, blocked, now, rate, config):
    """Install only the new API; keep all existing auth and PIN routes unchanged."""
    s = app['store']; hub = LockedCallHub(store=s, ringing=ringing, blocked=blocked, now=now)
    s.locked_call_hub = hub

    async def ticket(request):
        user, session = push_session(request)
        rate(request, 'locked-call:'+user, 12)
        binding = request.headers.get('X-FS-Push-Binding', '')
        if not binding or not s.one('SELECT 1 FROM push_registrations WHERE session_id=? AND binding=?', (session, binding)):
            raise web.HTTPForbidden()
        body = await request.json()
        call_id = body.get('callId') if isinstance(body, dict) else None
        c = ringing(s, user)
        if not c or c['callId'] != call_id: raise web.HTTPConflict()
        response = await config(request)
        ice = json.loads(response.text)['iceServers']
        c = ringing(s, user)
        if not c or c['callId'] != call_id or not s.one('SELECT 1 FROM sessions WHERE token=? AND user=? AND expires>?', (session,user,now())) or not s.one('SELECT 1 FROM push_registrations WHERE session_id=? AND binding=?', (session,binding)):
            raise web.HTTPConflict()
        value = hub.tickets.issue(user=user, peer=c['from'], room=c['room'], call_id=c['callId'], session_hash=session, remaining_ms=c['remainingMs'], binding=binding)
        return web.json_response({'ticket': value, 'callId': c['callId'], 'room': c['room'], 'video': bool(c['video']), 'iceServers': ice}, headers={'Cache-Control':'no-store'})

    app.router.add_post('/api/calls/locked-ticket', ticket)
    app.router.add_get('/api/calls/locked-socket', hub.socket)
    return hub
