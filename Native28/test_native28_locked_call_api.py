import os,unittest
from unittest.mock import patch
import test_server

class Native28LockedCallAPI(unittest.IsolatedAsyncioTestCase):
 h=test_server.APITest.h
 register=test_server.APITest.register
 async def asyncSetUp(self):
  with patch.dict(os.environ,{'FS_LOCKED_CALLS':'1'}):
   await test_server.APITest.asyncSetUp(self)
 asyncTearDown=test_server.APITest.asyncTearDown
 async def test_native_answer_scope_and_normal_peer_compatibility(self):
  self.app['store'].push.transport=lambda *args:True
  binding='native28_binding_0123456789'
  response=await self.client.post('/api/push/registration',headers=self.h(self.b),json={'registration':'FCM_native28_registration_012345','binding':binding})
  self.assertEqual(response.status,200)
  a=await self.client.ws_connect('/api/socket');self.addAsyncCleanup(a.close)
  await a.send_json({'token':self.a['token'],'callIds':True});await a.receive_json(timeout=2)
  call={'room':self.room,'callId':'locked_call_native28_123'}
  await a.send_json({'type':'call','video':False,**call});self.assertEqual((await a.receive_json(timeout=2))['type'],'call')
  path='/api/calls/locked-ticket';headers={**self.h(self.b),'X-FS-Push-Binding':binding}
  self.assertEqual((await self.client.post(path,headers=self.h(self.b),json={'callId':call['callId']})).status,403)
  self.assertEqual((await self.client.post(path,headers=headers,json={'callId':'foreign_call'})).status,409)
  response=await self.client.post(path,headers=headers,json={'callId':call['callId']});self.assertEqual(response.status,200,await response.text());ticket=await response.json()
  self.assertEqual(set(ticket),{'ticket','callId','room','video','iceServers'})
  self.assertEqual((await self.client.get('/api/me',headers={'Authorization':'Bearer '+ticket['ticket']})).status,401)
  isolated_origin='https://fs-locked-call.invalid'
  self.assertEqual((await self.client.get('/api/me',headers={**self.h(self.b),'Origin':isolated_origin})).status,403)
  # Set feature env for this test's isolated-origin boundary; never alter production configuration.
  with patch.dict(os.environ,{'FS_LOCKED_CALLS':'1'}):
   ws=await self.client.ws_connect('/api/calls/locked-socket',headers={'Origin':isolated_origin});self.addAsyncCleanup(ws.close)
   await ws.send_json({'ticket':ticket['ticket']});self.assertEqual((await ws.receive_json(timeout=2))['type'],'ready')
   await ws.send_json({'type':'accepted',**call});self.assertEqual((await ws.receive_json(timeout=2))['type'],'accepted');self.assertEqual((await a.receive_json(timeout=2))['type'],'accepted')
   await a.send_json({'type':'offer','description':{'type':'offer','sdp':'test-offer'},**call})
   self.assertEqual((await ws.receive_json(timeout=2))['description']['sdp'],'test-offer')
   await a.receive_json(timeout=2) # normal sender echo
   await ws.send_json({'type':'answer','description':{'type':'answer','sdp':'test-answer'},**call})
   self.assertEqual((await a.receive_json(timeout=2))['description']['sdp'],'test-answer')
   await ws.send_json({'type':'hangup',**call});self.assertEqual((await a.receive_json(timeout=2))['type'],'hangup')
   self.assertFalse(self.app['store'].calls)
