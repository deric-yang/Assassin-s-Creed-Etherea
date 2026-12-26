"""Bake chamber choreography, review contacts and verify round-trip FK."""
from pathlib import Path
from collections import defaultdict
from silk_proof import build,report,PARTS,OUT,pack,ROOT,json
def bake():
    actors=defaultdict(list)
    checks=[]
    for k in PARTS:
        s=build(k)
        row=report(s)
        m=s.finish()
        reach=max((v[1] for v in row['pads'].values()),default=0.)
        plant=min(v[0] for v in row['soles'].values())
        print(k,m.n,'pad max',reach,'plant',plant,'fastest joint',row['degrees'][0],flush=True)
        assert plant>=-.59 and reach<5. and row['degrees'][0][0]<8.,row
        actors[s.r].append(m)
        checks.append(row)
    receipt={}
    for r,clips in actors.items():
        _,data=pack(r,clips,'SilkChamber')
        receipt[r.name]=data
    (OUT/'Soloists.json').write_text(json.dumps(dict(controls=checks,rigs=receipt),indent=2))
if __name__=='__main__':bake()
