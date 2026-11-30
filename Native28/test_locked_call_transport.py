import unittest
from aiohttp import web, WSMsgType
from aiohttp.test_utils import TestServer, TestClient
from locked_call_transport import install_locked_calls

class Store:
    def __init__(self):
        self.calls = {'callee':dict(id='call-id',room='room-id',initiator='caller',peer='caller'), 'caller':dict(id='call-id',room='room-id',initiator='caller',peer='callee')}
        self.valid=True; self.binding=True; self.connected=None; self.ended=None; self.events=[]
    def one(self,q,args):
        if 'FROM sessions' in q:return {'ok':1} if self.valid and args[:2]==('session-hash','callee') else None
        if 'FROM push_registrations' in q:return {'ok':1} if self.binding and args==('session-hash','binding') else None
        if 'FROM calls' in q:return {'connected':self.connected,'ended':self.ended}
        raise AssertionError(q)
    def run(self,q,args):
        if 'SET connected' in q:self.connected=args[0]
        else:self.ended=args[0]
    async def emit(self,user,event):
        self.events.append((user,event));await self.locked_call_hub.emit(user,event)
    async def broadcast(self,room,event):
        for user in ('caller','callee'):await self.emit(user,event)

def ringing(s,u):
    if u=='callee' and u in s.calls and s.connected is None and s.ended is None:
        return {'callId':'call-id','room':'room-id','from':'caller','remainingMs':45000,'video':False}

def session(req):
    if req.headers.get('Authorization')!='Bearer native-token':raise web.HTTPUnauthorized()
    return 'callee','session-hash'
async def config(req):return web.json_response({'iceServers':[]})

class TransportTest(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.store=Store();app=web.Application();app['store']=self.store
        self.hub=install_locked_calls(app,push_session=session,ringing=ringing,blocked=lambda *args:False,now=lambda:123,rate=lambda *args:None,config=config)
        self.client=TestClient(TestServer(app));await self.client.start_server()
        self.headers={'Authorization':'Bearer native-token','X-FS-Push-Binding':'binding'}
    async def asyncTearDown(self):await self.client.close()
    async def ticket(self,call='call-id',headers=None):
        return await self.client.post('/api/calls/locked-ticket',json={'callId':call},headers=self.headers if headers is None else headers)
    async def open(self):
        r=await self.ticket();self.assertEqual(r.status,200);d=await r.json();self.assertNotIn('token',d)
        ws=await self.client.ws_connect('/api/calls/locked-socket');await ws.send_json({'ticket':d['ticket']});self.assertEqual((await ws.receive_json(timeout=2))['type'],'ready');return ws,d
    async def accept(self,ws):
        await ws.send_json({'type':'accepted','room':'room-id','callId':'call-id'})
        self.assertEqual((await ws.receive_json(timeout=2))['type'],'accepted')
        self.assertIsNotNone(self.store.connected)
    async def test_ticket_checks(self):
        self.assertEqual((await self.ticket(headers={})).status,401)
        self.assertEqual((await self.ticket(headers={'Authorization':'Bearer native-token'})).status,403)
        self.assertEqual((await self.ticket(call='other')).status,409)
        self.store.binding=False;self.assertEqual((await self.ticket()).status,403)
    async def test_replay_and_filter(self):
        ws,d=await self.open();other=await self.client.ws_connect('/api/calls/locked-socket');await other.send_json({'ticket':d['ticket']});self.assertIn((await other.receive(timeout=2)).type,(WSMsgType.CLOSE,WSMsgType.CLOSED));await other.close()
        await self.accept(ws)
        await ws.send_json({'type':'message','room':'room-id','callId':'call-id','payload':'private'})
        await self.store.emit('callee',{'type':'message','room':'room-id','callId':'call-id','from':'caller','payload':'secret'})
        await self.store.emit('callee',{'type':'offer','room':'room-id','callId':'call-id','from':'caller','description':{'type':'offer','sdp':'v=0'},'secret':'x'})
        r=await ws.receive_json(timeout=2);self.assertEqual(r['type'],'offer');self.assertNotIn('secret',r)
        self.assertFalse(any(e['type']=='message' and u=='caller' for u,e in self.store.events))
        await ws.send_json({'type':'hangup','room':'room-id','callId':'call-id'});await ws.receive(timeout=2);await ws.close();self.assertEqual(self.store.calls,{})
    async def test_revoked_session_ends_active_call(self):
        ws,_=await self.open();await self.accept(ws);self.store.valid=False
        msg=await ws.receive(timeout=3);self.assertIn(msg.type,(WSMsgType.CLOSE,WSMsgType.CLOSED));self.assertEqual(self.store.calls,{});await ws.close()
    async def test_other_device_answer_does_not_end_call(self):
        ws,_=await self.open();self.store.connected=123
        msg=await ws.receive(timeout=3);self.assertIn(msg.type,(WSMsgType.CLOSE,WSMsgType.CLOSED));self.assertIn('callee',self.store.calls);await ws.close()
    async def test_ticket_cannot_create_general_session(self):
        ws,d=await self.open();self.assertEqual((await self.ticket(headers={'Authorization':'Bearer '+d['ticket'],'X-FS-Push-Binding':'binding'})).status,401);await ws.close()
    async def test_unregistered_device_ends_active_call(self):
        ws,_=await self.open();await self.accept(ws);self.store.binding=False
        msg=await ws.receive(timeout=3);self.assertIn(msg.type,(WSMsgType.CLOSE,WSMsgType.CLOSED));self.assertEqual(self.store.calls,{});await ws.close()
