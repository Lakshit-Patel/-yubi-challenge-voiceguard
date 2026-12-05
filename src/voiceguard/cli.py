import argparse
import json
import time
from collections import Counter
from .core import audit_call
from .demo import generate

def records(path):
    with open(path, encoding='utf-8') as f:
        for line in f:
            try: yield json.loads(line), None
            except (ValueError, RecursionError): yield None, None

def main():
    p=argparse.ArgumentParser(description='VoiceGuard structured evidence auditor')
    g=p.add_mutually_exclusive_group(required=True)
    g.add_argument('--input'); g.add_argument('--demo',type=int)
    p.add_argument('--output'); p.add_argument('--seed',type=int,default=42)
    a=p.parse_args()
    if a.demo is not None and a.demo<1: p.error('--demo must be positive')
    counts=Counter(); durations=[]; codes=Counter(); start=time.perf_counter()
    source=records(a.input) if a.input else generate(a.demo,a.seed)
    out=open(a.output,'w',encoding='utf-8') if a.output else None
    try:
        for record, expected in source:
            t=time.perf_counter_ns(); result=audit_call(record); durations.append(time.perf_counter_ns()-t)
            counts[result['status']]+=1
            if expected is not None: counts['label_mismatch']+=int(expected != (result['status']=='FAIL'))
            codes.update(v['code'] for v in result['violations'])
            if out: out.write(json.dumps(result)+'\n')
    finally:
        if out: out.close()
    elapsed=time.perf_counter()-start; durations.sort(); n=len(durations)
    def percentile(q): return durations[max(0, __import__('math').ceil(n*q)-1)]/1e6 if n else 0
    print(json.dumps({'calls':n,'counts':dict(counts),'violations':dict(codes),'elapsed_seconds':elapsed,
        'calls_per_second':n/elapsed,'audit_latency_ms':{'p50':percentile(.5),'p95':percentile(.95),'p99':percentile(.99)}},indent=2))
if __name__=='__main__': main()
