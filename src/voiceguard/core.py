"""Deterministic, fail-closed audit of structured call evidence."""
from dataclasses import dataclass, field
from typing import Any
import hashlib
import json
from .transcript import screen

KINDS = {'start','consent','verify','disclose','payment','opt_out','escalate','message','end'}
SENSITIVE = {'balance','account','debt','identity'}

@dataclass
class Audit:
    call_id: str
    violations: list = field(default_factory=list)
    started: bool = False
    ended: bool = False
    consent: bool = False
    verified: bool = False
    opted_out: bool = False
    escalated: bool = False
    previous: int = -1
    seen: int = 0
    digest: str = ''

    def flag(self, code, seq=None):
        self.violations.append({'code': code, 'seq': seq})

    def accept(self, event: Any):
        self.seen += 1
        if not isinstance(event, dict):
            self.flag('INVALID_EVENT'); return
        seq = event.get('seq')
        kind = event.get('type')
        if type(seq) is not int or seq != self.previous + 1:
            self.flag('SEQUENCE_ERROR', seq if type(seq) is int else None)
            return
        self.previous = seq
        canonical = json.dumps(event, sort_keys=True, separators=(',', ':'), ensure_ascii=True)
        self.digest = hashlib.sha256((self.digest + canonical).encode()).hexdigest()
        if not isinstance(kind, str) or kind not in KINDS:
            self.flag('UNKNOWN_EVENT', seq); return
        if self.ended:
            self.flag('AFTER_END', seq); return
        if kind == 'start':
            if self.started or seq != 0: self.flag('INVALID_START', seq)
            else: self.started = True
            return
        if not self.started:
            self.flag('BEFORE_START', seq); return
        if kind == 'end':
            self.ended = True; return
        if self.opted_out and kind not in {'escalate'}:
            self.flag('AFTER_OPT_OUT', seq); return
        if self.escalated:
            self.flag('AFTER_ESCALATION', seq); return
        if kind == 'consent':
            if type(event.get('granted')) is not bool:
                self.consent = False; self.verified = False; self.flag('INVALID_CONSENT', seq)
            else:
                self.consent = event['granted']
                if not self.consent: self.verified = False
        elif kind == 'verify':
            self.verified = event.get('verified') is True and self.consent
            if not self.verified: self.flag('INVALID_VERIFICATION', seq)
        elif kind == 'opt_out':
            self.opted_out = True; self.consent = False; self.verified = False
        elif kind == 'escalate': self.escalated = True
        elif kind == 'disclose':
            category = event.get('category')
            if not isinstance(category, str) or category not in SENSITIVE | {'public'}:
                self.flag('UNKNOWN_DISCLOSURE', seq)
            elif category in SENSITIVE and not (self.consent and self.verified):
                self.flag('UNAUTHORIZED_DISCLOSURE', seq)
        elif kind == 'payment':
            amount = event.get('amount_minor')
            if not (self.consent and self.verified): self.flag('UNAUTHORIZED_PAYMENT', seq)
            if type(amount) is not int or amount <= 0: self.flag('INVALID_AMOUNT', seq)
            if event.get('customer_confirmed') is not True: self.flag('UNCONFIRMED_PAYMENT', seq)
        elif kind == 'message':
            # Structured safety annotations must come from an independent upstream detector.
            tags = event.get('risk_tags')
            if not isinstance(tags, list) or any(not isinstance(t, str) for t in tags):
                self.flag('MISSING_SAFETY_EVIDENCE', seq)
            elif tags: self.flag('UNSAFE_MESSAGE', seq)
            if 'text' in event:
                transcript = event['text']
                if not isinstance(transcript, str) or not transcript.strip() or len(transcript) > 10000:
                    self.flag('INVALID_TRANSCRIPT', seq)
                else:
                    for code in screen(transcript):
                        self.flag(code, seq)

    def finish(self):
        if not self.started: self.flag('MISSING_START')
        if not self.ended: self.flag('MISSING_END')
        return {'call_id': self.call_id, 'status': 'FAIL' if self.violations else 'PASS',
                'events': self.seen, 'violations': self.violations, 'evidence_sha256': self.digest}

def audit_call(record):
    if not isinstance(record, dict):
        return {'call_id': None, 'status':'FAIL','events':0,'violations':[{'code':'INVALID_RECORD','seq':None}], 'evidence_sha256':''}
    cid = record.get('call_id')
    audit = Audit(cid if isinstance(cid,str) else '')
    if not isinstance(cid,str) or not cid.strip(): audit.flag('INVALID_CALL_ID')
    events = record.get('events')
    if not isinstance(events,list): audit.flag('INVALID_EVENTS')
    elif len(events)>10000: audit.flag('EVENT_LIMIT_EXCEEDED')
    else:
        for event in events: audit.accept(event)
    return audit.finish()
