"""Check the signed bend plane against the posed local joint axes.
Report geometric diagnostics, not a substitute for garment review in UE.
"""
from stride_rig import *
import csv, sys
Z=np.array([0.,0.,1.])
def moves(name):
    seen=set()
    for rev in [DEFS[name],*variants(name)]:
        r=Rig(name,rev)
        for k in r.tracks:
            if k in seen:raise ValueError(('duplicate',name,k))
            seen.add(k)
            yield r,k
def variants(name):
    for file in sorted((ROOT/'Design').glob('*_moves.json')):
        if file.stem.startswith(('stride','rover','fam','wander')):continue
        doc=json.loads(file.read_text())
        if name in doc:
            yield from doc[name] if type(doc[name])==list else [doc[name]]
def deg(a,b):return np.rad2deg(np.arccos(np.clip((unit(a)*unit(b)).sum(axis=-1),-1.,1.)))
def measure(r,m,s,arm):
    keys=['upperarm','lowerarm','hand'] if arm else ['thigh','calf','foot']
    a,b,c=[p+'_'+s for p in keys]
    d=m.P[b]-m.P[a]; e=m.P[c]-m.P[b]
    u=unit(d);v=unit(e)
    normal=unit(np.cross(u,v))
    direction=1. if arm else -1.
    plane=direction*(m.Q[a]@unit(np.cross(unit(r.delta[b]),Z)))
    # Where the elbow or the knee should point, in the world frame.
    sine=(normal*plane).sum(axis=1)
    bend=deg(d,e)
    signed=np.where(sine>=0.,bend,-bend)
    ref=unit(np.cross(plane,u))
    swing=np.rad2deg(np.arcsin(np.clip((v*plane).sum(1),-1.,1.)))
    angle=np.rad2deg(np.arctan2((v*ref).sum(1),(v*u).sum(1)))
    roll=np.rad2deg(mag(rv(inv(m.Q[b])@m.Q[c])))
    side=(m.Q[a]@unit(r.delta[b]))
    axis=np.rad2deg(np.arcsin(np.clip((np.cross(u,v)*side).sum(1),-1.,1.)))
    relative=inv(m.Q['spine_03' if arm else 'pelvis'])
    # A second independent check against the leg bend in body space.
    # Deep crouches, tumbling and the folded leg can approach 90 degrees.
    body=mul(relative,normal)
    bad=(sine<0.)&(bend>3.75)
    cor=(abs(swing)>15.)&(bend>5.)
    return dict(n=m.n,bad=int(bad.sum()),low=float(angle.min()),high=float(bend.max()),
                offaxis=float(np.abs(swing).max()),skew=int(cor.sum()),tip=float(roll.max()),
                opposite=int((((body[:,0]*(1. if arm else -1.))>.06)&(bend>6.)).sum()),
                worst=int(angle.argmin()),kink=int(bend.argmax()))
def check(r,m):
    data=[]
    for arm in (True,False):
        for s in SIDES:data.append(dict(name=r.name,version=r.version,clip=m.clip,side=s,limb='arm' if arm else 'leg',**measure(r,m,s,arm)))
    return data
def write(rows,tag):
    f=CACHE/(tag+'.csv')
    with f.open('w',encoding='utf8',newline='') as stream:
        wr=csv.DictWriter(stream,fieldnames=rows[0].keys())
        wr.writeheader();wr.writerows(rows)
    for limb in ('arm','leg'):
        data=[x for x in rows if x['limb']==limb]
        print(limb,len(data),'samples',sum(x['n'] for x in data),'reversed',sum(x['bad'] for x in data),
            'plane',sum(x['skew'] for x in data),'opposite',sum(x['opposite'] for x in data),
            'excess flex',len([x for x in data if x['high']>155]),'tip>85',len([x for x in data if x['tip']>85]))
        print('lowest signed bends (deg)',[(x['name'],x['clip'],x['side'],int(x['low'])) for x in sorted(data,key=lambda q:q['low'])[:4]])
    print('total sequences',len(rows)//4)
def before(names):
    rows=[]
    for name in names:
        for r,k in moves(name):rows+=check(r,r.read(k))
    write(rows,'Before' if names==HUMANS else 'Group')
if __name__=='__main__':before(sys.argv[1:] or HUMANS)
