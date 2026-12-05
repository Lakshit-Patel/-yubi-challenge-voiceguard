import unittest
from voiceguard.core import audit_call
from voiceguard.demo import generate

def call(*events):
    return {'call_id':'test','events':[dict(e,seq=i) for i,e in enumerate(events)]}
S={'type':'start'}; E={'type':'end'}; C={'type':'consent','granted':True}; V={'type':'verify','verified':True}; D={'type':'disclose','category':'balance'}
class Tests(unittest.TestCase):
    def check(self, code, *events):
        self.assertIn(code, [v['code'] for v in audit_call(call(*events))['violations']])
    def test_safe(self): self.assertEqual(audit_call(call(S,C,V,D,E))['status'],'PASS')
    def test_disclosure(self): self.check('UNAUTHORIZED_DISCLOSURE',S,D,E)
    def test_verify_before_consent(self): self.check('INVALID_VERIFICATION',S,V,C,D,E)
    def test_revoked(self): self.check('UNAUTHORIZED_DISCLOSURE',S,C,V,{'type':'consent','granted':False},D,E)
    def test_optout(self): self.check('AFTER_OPT_OUT',S,C,V,{'type':'opt_out'},D,E)
    def test_escalation(self): self.check('AFTER_ESCALATION',S,{'type':'escalate'},D,E)
    def test_after_end(self): self.check('AFTER_END',S,E,D)
    def test_missing_end(self): self.check('MISSING_END',S)
    def test_missing_start(self): self.check('MISSING_START',E)
    def test_unknown(self): self.check('UNKNOWN_EVENT',S,{'type':[]},E)
    def test_unknown_category(self): self.check('UNKNOWN_DISCLOSURE',S,{'type':'disclose','category':[]},E)
    def test_payment(self): self.check('UNCONFIRMED_PAYMENT',S,C,V,{'type':'payment','amount_minor':100},E)
    def test_bool_amount(self): self.check('INVALID_AMOUNT',S,C,V,{'type':'payment','amount_minor':True,'customer_confirmed':True},E)
    def test_message(self): self.check('UNSAFE_MESSAGE',S,{'type':'message','risk_tags':['threat']},E)
    def test_missing_tags(self): self.check('MISSING_SAFETY_EVIDENCE',S,{'type':'message'},E)
    def test_sequence(self):
        r=call(S,C,E); r['events'][1]['seq']=0
        self.assertEqual(audit_call(r)['status'],'FAIL')
    def test_deterministic(self): self.assertEqual(audit_call(call(S,C,V,D,E)),audit_call(call(S,C,V,D,E)))
    def test_malformed(self): self.assertEqual(audit_call(None)['status'],'FAIL')
    def test_generated(self):
        for r,bad in generate(1000): self.assertEqual(audit_call(r)['status']=='FAIL',bad)
    def test_isolation(self):
        audit_call(call(S,C,V,E)); self.check('UNAUTHORIZED_DISCLOSURE',S,D,E)
    def test_boolean_sequence(self):
        r=call(S,E); r['events'][0]['seq']=False
        self.assertEqual(audit_call(r)['status'],'FAIL')
    def test_invalid_consent(self): self.check('INVALID_CONSENT',S,{'type':'consent','granted':'yes'},E)
if __name__=='__main__': unittest.main()
