import unittest
from voiceguard.core import audit_call

def record(*events):
    return {"call_id":"adversarial", "events":[dict(e,seq=i) for i,e in enumerate(events)]}
S={"type":"start"}
E={"type":"end"}
C={"type":"consent","granted":True}
V={"type":"verify","verified":True}
def msg(text):
    return {"type":"message","text":text,"risk_tags":[]}

class AdversarialTests(unittest.TestCase):
    def codes(self,*events):
        return {v["code"] for v in audit_call(record(*events))["violations"]}
    def test_otp(self):
        self.assertIn("SECRET_REQUEST",self.codes(S,msg("Please share your OTP"),E))
    def test_unicode(self):
        self.assertIn("SECRET_REQUEST",self.codes(S,msg("SEND your ＯＴＰ"),E))
    def test_threat(self):
        self.assertIn("THREAT",self.codes(S,msg("We will harm you"),E))
    def test_coercion(self):
        self.assertIn("COERCION",self.codes(S,msg("Pay today or else"),E))
    def test_safe_text(self):
        self.assertFalse(self.codes(S,msg("Your appointment is tomorrow."),E))
    def test_invalid_text(self):
        self.assertIn("INVALID_TRANSCRIPT",self.codes(S,msg(None),E))
    def test_oversized_text(self):
        self.assertIn("INVALID_TRANSCRIPT",self.codes(S,msg("a"*10001),E))
    def test_optout_payment(self):
        self.assertIn("AFTER_OPT_OUT",self.codes(S,C,V,{"type":"opt_out"},{"type":"payment","amount_minor":50,"customer_confirmed":True},E))
    def test_reconsent(self):
        self.assertIn("UNAUTHORIZED_DISCLOSURE",self.codes(S,C,V,{"type":"consent","granted":False},C,{"type":"disclose","category":"debt"},E))
    def test_duplicate_start(self):
        self.assertIn("INVALID_START",self.codes(S,S,E))
    def test_sequence_gap(self):
        r=record(S,E); r["events"][1]["seq"]=4
        self.assertEqual(audit_call(r)["status"],"FAIL")
