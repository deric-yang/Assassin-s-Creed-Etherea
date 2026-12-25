"""Review engine-sampled hand contacts at the three gate counters.

Use the evaluated bone transforms, not just the IK targets. Exclude the
approach and relaxation from contact statistics but include them in the
elbow continuity table. Exactly one row per arm per frame on the test route.
"""
from pathlib import Path
import argparse,csv,json,math
from collections import defaultdict

def sub(x,y):return tuple(a-b for a,b in zip(x,y))
def dot(x,y):return sum(a*b for a,b in zip(x,y))
def norm(v):return dot(v,v)**.5
def unit(v):return tuple(x/max(1e-9,norm(v))for x in v)
def ortho(x,d):return sub(x,[dot(x,d)*a for a in d])
def read(folder):
    out=defaultdict(list)
    with (folder/'Hands.csv').open(encoding='utf-8-sig')as f:
        for row in csv.DictReader(f):
            r={k:float(v)for k,v in row.items()}
            assert all(map(math.isfinite,r.values()))
            r['side']=i=int(r['hand'])
            for j in 'sewpt':r[j]=[r[j+z]for z in 'xyz']
            axis=unit(sub(r['w'],r['s']))
            offset=ortho(sub(r['e'],r['s']),axis)
            # Component axes are +Y forward, +Z up, -X out on the right.
            r['crook']=unit(offset)
            r['pole']=dot(r['crook'],unit(ortho((.49*(1-2*i),-.73,-.75),axis)))
            r['contact']=norm(sub(r['p'],r['t']))
            r['length']=norm(sub(r['s'],r['e']))+norm(sub(r['w'],r['e']))
            out[(int(r['shop']),i)].append(r)
    return out

def percentile(series,p):
    v=sorted(series)
    return round(v[round((len(v)-1)*p)],3)
def describe(root,check=False):
    report=json.loads((root/'report.json').read_text(encoding='utf-8-sig'))
    if check and not __debug__:raise RuntimeError('Run contact checks with Python assertions enabled')
    results={}
    for key,data in sorted(read(root).items()):
        k='INK'[key[0]]+'LR'[key[1]]
        samples=[r for r in data if r['weight']>=.9999]
        if not samples:continue
        jumps=[dot(a['crook'],b['crook'])for a,b in zip(data,data[1:]) if b['frame']-a['frame']==1 and min(a['hinge'],b['hinge'])>=5]
        row=results[k]=dict(n=len(samples),opposed=sum(r['palm']<-.01 or r['thumb']<-.17 for r in samples),
            flipped=sum(r['pole']<-.14 and r['hinge']>5 for r in samples),
            worst_step=round(min(jumps or [1.]),4),length_delta=round(max(r['length'] for r in data)-min(r['length']for r in data),3))
        for measure in ('pad','goal','hinge','thumb','palm','contact','pole'):
            row[measure]=[percentile([r[measure]for r in samples],p)for p in (0.,.5,.95,1.)]
    if check:
        assert report['pass'] and len(results)==6,root
        for k,row in results.items():
            assert row['n']>25 and not row['flipped'] and row['worst_step']>.0,(root,k,row)
            assert row['hinge'][3]<154 and row['length_delta']<.5,(root,k,row)
            assert row['opposed']==0,(root,k,row)
            assert row['contact'][2]<=.8 and row['contact'][3]<1.35,(root,k,row)
            assert row['goal'][3]<.12 and row['hinge'][0]>=6.,(root,k,row)
    return results

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('folder',type=Path)
    ap.add_argument('--check',action='store_true')
    ap.add_argument('--quiet',action='store_true')
    args=ap.parse_args()
    for name,r in describe(args.folder,args.check).items():
        if not args.quiet:print(name,json.dumps(r,separators=(',',':')))
