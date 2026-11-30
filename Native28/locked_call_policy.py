"""Single-use, call-only grants. Never create a normal account session."""
from dataclasses import dataclass
import hashlib
import secrets
import time

INBOUND = frozenset({'accepted', 'answer', 'ice', 'hangup', 'call-rejected', 'restart-request'})
OUTBOUND = frozenset({'offer', 'ice', 'hangup', 'call-rejected'})

@dataclass(frozen=True)
class Grant:
    user: str
    peer: str
    room: str
    call_id: str
    session_hash: str
    expires: float
    binding: str = ''

    def inbound(self, frame):
        if not isinstance(frame, dict) or not isinstance(frame.get('type'), str) or frame.get('type') not in INBOUND:
            return None
        if frame.get('room') != self.room or frame.get('callId') != self.call_id:
            return None
        kind = frame['type']
        result = {'type': kind, 'room': self.room, 'callId': self.call_id}
        if kind == 'answer':
            desc = frame.get('description')
            if not isinstance(desc, dict) or desc.get('type') != 'answer' or not isinstance(desc.get('sdp'), str) or len(desc['sdp']) > 100000:
                return None
            result['description'] = {'type': 'answer', 'sdp': desc['sdp']}
        if kind == 'ice':
            candidate = frame.get('candidate')
            if not valid_candidate(candidate):
                return None
            result['candidate'] = {k: candidate[k] for k in ('candidate', 'sdpMid', 'sdpMLineIndex', 'usernameFragment') if k in candidate}
        return result

    def outbound(self, frame):
        if not isinstance(frame, dict) or not isinstance(frame.get('type'), str) or frame.get('type') not in OUTBOUND or frame.get('room') != self.room or frame.get('callId') != self.call_id:
            return None
        if frame.get('from') != self.peer and not (frame.get('from') == 'server' and frame['type'] in ('hangup', 'call-rejected')):
            return None
        kind = frame['type']
        result = {'type': kind, 'room': self.room, 'callId': self.call_id, 'from': frame['from']}
        if kind == 'offer':
            d = frame.get('description')
            if not isinstance(d, dict) or d.get('type') != 'offer' or not isinstance(d.get('sdp'), str) or len(d['sdp']) > 100000:
                return None
            result['description'] = {'type': 'offer', 'sdp': d['sdp']}
        if kind == 'ice':
            c = frame.get('candidate')
            if not valid_candidate(c):
                return None
            result['candidate'] = {k: c[k] for k in ('candidate', 'sdpMid', 'sdpMLineIndex', 'usernameFragment') if k in c}
        return result

def valid_candidate(c):
    if not isinstance(c, dict) or not isinstance(c.get('candidate'), str) or len(c['candidate']) > 8192:
        return False
    for k in ('sdpMid', 'usernameFragment'):
        value = c.get(k)
        if value is not None and (not isinstance(value, str) or len(value) > 256):
            return False
    i = c.get('sdpMLineIndex')
    return i is None or (type(i) is int and 0 <= i < 128)

class Tickets:
    def __init__(self, clock=time.monotonic, limit=2048):
        self.clock, self.limit, self.pending = clock, limit, {}

    def issue(self, *, user, peer, room, call_id, session_hash, remaining_ms, binding=''):
        if not all(isinstance(x, str) and x for x in (user, peer, room, call_id, session_hash)) or user == peer or type(remaining_ms) is not int or remaining_ms <= 0:
            raise ValueError('Invalid incoming call grant')
        now = self.clock()
        self.pending = {k: g for k, g in self.pending.items() if g.expires > now and not (g.user == user and g.call_id == call_id)}
        if len(self.pending) >= self.limit:
            raise ValueError('Too many pending grants')
        ticket = secrets.token_urlsafe(32)
        self.pending[hashlib.sha256(ticket.encode()).digest()] = Grant(user, peer, room, call_id, session_hash, now + min(15, remaining_ms / 1000), binding)
        return ticket

    def consume(self, ticket):
        if not isinstance(ticket, str) or len(ticket) != 43:
            return None
        grant = self.pending.pop(hashlib.sha256(ticket.encode()).digest(), None)
        return grant if grant and grant.expires > self.clock() else None
