import unittest
from locked_call_policy import Tickets

class ScopeTest(unittest.TestCase):
    def setUp(self):
        self.t = 10
        self.v = Tickets(lambda: self.t)
        self.args = dict(user='callee', peer='caller', room='r1', call_id='c1', session_hash='private-hash', remaining_ms=45000)
    def issue(self): return self.v.issue(**self.args)
    def grant(self): return self.v.consume(self.issue())
    def test_single_use(self):
        ticket = self.issue(); self.assertIsNotNone(self.v.consume(ticket)); self.assertIsNone(self.v.consume(ticket))
    def test_expiry(self):
        ticket = self.issue(); self.t += 15; self.assertIsNone(self.v.consume(ticket))
    def test_ring_deadline(self):
        self.args['remaining_ms']=500; ticket=self.issue(); self.t+=0.5; self.assertIsNone(self.v.consume(ticket))
    def test_reissue_invalidates_old(self):
        old=self.issue(); new=self.issue(); self.assertIsNone(self.v.consume(old)); self.assertIsNotNone(self.v.consume(new))
    def test_no_general_account_actions(self):
        g=self.grant()
        for kind in ('message','rooms','profile','call','group-call-join','typing-v1','logout','offer'):
            self.assertIsNone(g.inbound(dict(type=kind,room='r1',callId='c1')))
    def test_cross_call_rejected(self):
        g=self.grant(); self.assertIsNone(g.inbound(dict(type='accepted',room='r2',callId='c1'))); self.assertIsNone(g.inbound(dict(type='accepted',room='r1',callId='c2')))
    def test_inbound_projection(self):
        g=self.grant(); self.assertEqual(g.inbound(dict(type='accepted',room='r1',callId='c1',from_user='spoof',token='secret')),dict(type='accepted',room='r1',callId='c1'))
    def test_outbound_privacy(self):
        g=self.grant()
        for kind in ('message','rooms','profile','read','typing-v1','call'):
            self.assertIsNone(g.outbound(dict(type=kind,room='r1',callId='c1',**{'from':'caller'})))
        self.assertIsNone(g.outbound(dict(type='offer',room='r1',callId='c1',**{'from':'other'})))
    def test_offer_projection(self):
        g=self.grant(); f=dict(type='offer',room='r1',callId='c1',description=dict(type='offer',sdp='v=0',token='secret'),**{'from':'caller','private':'message'})
        self.assertEqual(g.outbound(f),dict(type='offer',room='r1',callId='c1',description=dict(type='offer',sdp='v=0'),**{'from':'caller'}))
    def test_invalid_sdp_and_ice(self):
        g=self.grant(); self.assertIsNone(g.inbound(dict(type='answer',room='r1',callId='c1',description=dict(type='offer',sdp='v=0')))); self.assertIsNone(g.inbound(dict(type='ice',room='r1',callId='c1',candidate='bad')))

if __name__=='__main__': unittest.main()
