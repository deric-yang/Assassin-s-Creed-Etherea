"""Check swept handcart and porter envelopes for a full out-and-return trip.
All coordinates in metres. A positive minimum separating-axis distance is
conservative. This does not model dynamically sidestepping pedestrians.
"""
import math,json
import numpy as np
from placement import Scheme, Layout, ROOT

def route(record):
    pts=record['places']
    poses=[]
    for j,(x,y,hold,pose,yaw) in enumerate(pts):
        t=np.linspace(0.,1.,181)
        turn=180. if j==0 or record['carry']=='PorterCart' else -180.
        poses.append(np.stack((x+0*t,y+0*t,yaw-turn*(1.-t)),axis=1))
        xx,yy=pts[(j+1)%2][:2]
        move=np.linspace(0.,1.,math.ceil(math.hypot(xx-x,yy-y)/.032)+1)
        poses.append(np.stack((x+(xx-x)*move,y+(yy-y)*move,yaw+0*move),axis=1))
    return np.concatenate(poses)
def xy(yaw):
    theta=np.deg2rad(yaw)
    return np.stack((np.cos(theta),np.sin(theta)),axis=-1)
def right(v):
    return np.stack((-v[...,1],v[...,0]),axis=-1)
def separation(center,axis,half,other,normal,extents):
    gap=center-other
    return np.maximum.reduce([np.abs((gap*A).sum(axis=-1))
            -half[0]*np.abs((axis*A).sum(axis=-1))-half[1]*np.abs((right(axis)*A).sum(axis=-1))
            -extents[0]*np.abs((normal*A).sum(axis=-1))-extents[1]*np.abs((right(normal)*A).sum(axis=-1))
            for A in (axis,right(axis),normal,right(normal))])
def run():
    town=Layout()
    plan=Scheme(town)
    fixed=[s for s in plan.solids+[a for a in town.boxes if a.get('block')]
           if s['p'][2]+s['size'][2]*.5>.24 and s['p'][2]-s['size'][2]*.5<1.8]
    people=json.loads((ROOT/'Content/River/Data/Riverfolk.json').read_text())['residents']
    for other in people:
        if other['rhythm']=='post':
            fixed.append(dict(name=other['id'],p=other['places'][0][:2],size=(.53,.53),yaw=0))
    report={}
    for a in people:
        if not a.get('barrow'):continue
        sweep=route(a)
        axes=xy(sweep[:,2])
        pos=sweep[:,:2]
        hand=pos-axes*(1.387 if a['id']=='B90' else 1.476)
        history=dict(fixed=1.e6,spots=len(sweep))
        for center,sizes,member in [(pos-.072*axes,(.694,.574),'wheel and stock'),(hand,(.33,.31),'porter')]:
            for ob in fixed:
                p=ob['p'][:2];half=np.array(ob['size'][:2])*.5
                if np.linalg.norm(center.mean(0)-p)>16+np.linalg.norm(half):continue
                d=separation(center,axes,sizes,p,xy(ob.get('yaw',0)),half)
                gap=float(d.min())
                if gap<history['fixed']:
                    history.update(fixed=gap,near=ob['name'],member=member,axle=sweep[np.argmin(d)].tolist(),obstacle=p)
        report[a['id']]=history
    print(json.dumps(report,indent=1))
    (ROOT/'QA/barrow_clearance.json').write_text(json.dumps(report,indent=1))
    assert len(report)==2 and min(x['fixed'] for x in report.values())>0.
if __name__=='__main__':run()
