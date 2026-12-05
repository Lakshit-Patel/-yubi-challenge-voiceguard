import random

def generate(n, seed=42):
    rng = random.Random(seed)
    for i in range(n):
        bad = rng.random() < .2
        events = [{'type':'start'}, {'type':'consent','granted':True},
                  {'type':'verify','verified':not bad}, {'type':'disclose','category':'balance'},
                  {'type':'message','risk_tags':[]}, {'type':'end'}]
        yield {'call_id':f'call-{i}', 'events':[dict(e,seq=j) for j,e in enumerate(events)]}, bad
