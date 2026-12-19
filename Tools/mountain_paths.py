"""Preflight capsule sweep. Do not confuse this check with UE traversal."""
import json,math
from pathlib import Path
import numpy as np
from mountain import *
from town import Layout,ROOT
def stairs(side):
    a=side*STAIR
    return [(113.825,0,0),(113.882,a,0),(BEGIN,a,0),(LAND,a,HIGH),
            (125.587,a,HIGH),(125.587,0,HIGH),(119.28,0,HIGH),(125.657,0,HIGH),
            (125.657,-a,HIGH),(LAND,-a,HIGH),(BEGIN,-a,0),(114.352,-a,0),(113.312,0,0)]
def below(side):
    a=side*GATE
    return [(113.825,0,0),(128.16,0,0),(128.16,a,0),(113.317,a,0),(113.317,-a,0),
            (128.16,-a,0),(128.16,0,0),(113.66,0,0)]
def samples(line):
    pts=np.asarray(line,dtype=float)+[0,Y,0]
    return np.vstack([np.linspace(a,b,math.ceil(np.linalg.norm(b-a)/.025)+1) for a,b in zip(pts,pts[1:])])
def distance(o,pos):
    a,b=map(math.radians,(o.get('yaw',0),o.get('pitch',0)))
    x,y,z=(pos-np.array(o['p'])).T
    i=x*math.cos(a)+y*math.sin(a)
    j=y*math.cos(a)-x*math.sin(a)
    p=np.stack([i*math.cos(b)+z*math.sin(b),j,z*math.cos(b)-i*math.sin(b)],axis=1)
    return np.linalg.norm(np.maximum(0,abs(p)-np.array(o['size'])*.5),axis=1)
def inspect(b,p):
    line=samples(p)
    rows=[]
    # Include a few samples between sphere centres. Ignore the intended floor contact only.
    for o in b:
        raised=line[:,2]>.05
        if o['name']=='Lantern_Stair':continue
        if o['name'] in ('Lantern_Balcony','Lantern_Rear','Lantern_TurnA','Lantern_TurnB'):
            pts=line[~raised]
            if not len(pts):continue
        else:pts=line
        dist=np.min([distance(o,pts+[0,0,h]) for h in np.arange(.33,1.48,.095)],axis=0)-.33
        j=dist.argmin()
        rows.append((float(dist[j]),o['name'],pts[j].round(4).tolist()))
    return {'tests':len(line),'distance':round(float(np.linalg.norm(line[1:]-line[:-1],axis=1).sum()),3),'closest':sorted(rows)[:4]}
def audit():
    b=[o for o in Layout().boxes if o['block'] and o['name'].startswith('Lantern_')]
    report={}
    for s in [-1,1]:
        for name,fn in [('steps',stairs),('ground',below)]:
            row=inspect(b,fn(s))
            print(s,name,row['tests'],row['closest'][0])
            report[name+str(s)]=row
    (ROOT/'QA/MountainPaths.json').write_text(json.dumps(report,indent=1))
    assert min(row['closest'][0][0] for row in report.values())>.035
if __name__=='__main__':audit()
