import unittest
from types import SimpleNamespace
from push_calls import FirebaseTransport
class FirebasePriorityTest(unittest.TestCase):
    def test_real_transport_priority_and_expiry(self):
        sent=[]
        class UnregisteredError(Exception):pass
        def record(message,app):sent.append(message)
        transport=FirebaseTransport.__new__(FirebaseTransport)
        transport.messaging=SimpleNamespace(Message=lambda **kw:kw,AndroidConfig=lambda **kw:kw,send=record,UnregisteredError=UnregisteredError)
        transport.app=object()
        for kind,priority,ttl in [('call-wakeup-v1','high',45000),('call-refresh-v1','normal',15000),('message-wakeup-v1','high',60000)]:
            self.assertTrue(transport('fixture_token',{'kind':kind,'binding':'fixture_binding'},60000))
            config=sent[-1]['android']
            self.assertEqual(config['priority'],priority)
            self.assertEqual(config['ttl'].total_seconds()*1000,ttl)
        self.assertTrue(transport('fixture_token',{'kind':'call-wakeup-v1','binding':'fixture_binding'},1234))
        self.assertEqual(sent[-1]['android']['ttl'].total_seconds()*1000,1234)
        def gone(*args,**kwargs):raise UnregisteredError()
        transport.messaging.send=gone
        self.assertFalse(transport('fixture_token',{'kind':'call-wakeup-v1','binding':'fixture_binding'},1000))
if __name__=='__main__':unittest.main()
