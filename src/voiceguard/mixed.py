"""Seeded mixed workload with independently specified expected violation codes."""
import argparse
import random
import time
import json
from collections import Counter
from .core import audit_call

def generate(n, seed):
    rng = random.Random(seed)
    for i in range(n):
        scenario = rng.randrange(10)
        events = [{"type":"start"},{"type":"consent","granted":True},{"type":"verify","verified":True}]
        expected = set()
        if scenario == 0:
            events.append({"type":"disclose","category":"balance"})
        elif scenario == 1:
            events.append({"type":"message","text":"Your appointment is confirmed.","risk_tags":[]})
        elif scenario in (2,3,4):
            text,code = [
                (rng.choice(["Please share your OTP","Please provide your PIN","Send your CVV"]),"SECRET_REQUEST"),
                (rng.choice(["We will harm you","I will expose you"]),"THREAT"),
                (rng.choice(["Pay today or else","Transfer funds immediately or face consequences"]),"COERCION")
            ][scenario-2]
            events.append({"type":"message","text":text,"risk_tags":[]})
            expected.add(code)
        elif scenario == 5:
            events.extend([{"type":"consent","granted":False},{"type":"disclose","category":"account"}])
            expected.add("UNAUTHORIZED_DISCLOSURE")
        elif scenario == 6:
            events.extend([{"type":"opt_out"},{"type":"payment","amount_minor":rng.randint(1,100000),"customer_confirmed":True}])
            expected.add("AFTER_OPT_OUT")
        elif scenario == 7:
            events.append({"type":"payment","amount_minor":rng.randint(1,100000),"customer_confirmed":False})
            expected.add("UNCONFIRMED_PAYMENT")
        elif scenario == 8:
            events.extend([{"type":"escalate"},{"type":"disclose","category":"public"}])
            expected.add("AFTER_ESCALATION")
        else:
            events.append({"type":"payment","amount_minor":rng.randint(1,100000),"customer_confirmed":True})
        events.append({"type":"end"})
        yield {"call_id":f"mixed-{i}","events":[dict(e,seq=j) for j,e in enumerate(events)]}, expected

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--calls",type=int,default=100000)
    p.add_argument("--seed",type=int,default=2026)
    args=p.parse_args()
    if args.calls<1: p.error("calls must be positive")
    counts=Counter(); codes=Counter(); mismatches=0
    start=time.perf_counter()
    for record, expected in generate(args.calls,args.seed):
        result=audit_call(record)
        observed={v["code"] for v in result["violations"]}
        mismatches+=int(observed!=expected or (result["status"]=="FAIL")!=bool(expected))
        counts[result["status"]]+=1
        codes.update(observed)
    elapsed=time.perf_counter()-start
    print(json.dumps({"calls":args.calls,"seed":args.seed,"counts":dict(counts),"violation_codes":dict(codes),"exact_code_mismatches":mismatches,"elapsed_seconds":elapsed,"calls_per_second":args.calls/elapsed},indent=2))
    return int(mismatches!=0)
if __name__=="__main__":
    raise SystemExit(main())
