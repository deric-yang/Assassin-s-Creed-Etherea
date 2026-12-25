"""Check the sight lines and headroom of the western staircases against town
dressing and neighbouring plots. Use after stair_grade.py --verify, which
checks the terrain surfaces and the actual mesh of the timber walks.
"""
from collections import Counter
from itertools import groupby
import json

import numpy as np
import trimesh
from cart_envelope import transform
from loft_lens import RayMeshIntersector
from shelter import glb
from stair_grade import ROOT, catalogue, houses, stair_view
from west_scatter import CATALOGUE as items, KIT_NAMES, OUTPUT


def volumes(town,estate):
    upper = []
    low = []
    for role, parcel, p, axes, half in estate:
        if role=='shelf':continue
        low.append(p - [2.,2.,.06])
        upper.append(p+[2.,2.,2.11])
    for parcel,origin,axes,s in houses():
        flight = np.array([p for role,n,p,_,_ in estate if role=='front' and n==parcel])
        eye, target = stair_view(flight,axes,s)
        low.append(target - [2.3,4.,.2]*np.array(s))
        upper.append(target + [4.9,4.,5.5]*np.array(s))
    lo, up = map(np.array,(low,upper))
    for i,item in enumerate(town):
        name=item['mesh']
        if name in ('Headwaters','OrchardRidge','ScreeCourt','FenContact'): continue
        mat=transform(item)
        origin=np.array(item['p'])
        bottom,top=np.asarray([items[name][k]for k in ('min','max')])
        centre=origin+mat@((top+bottom)*.5)
        reach=np.abs(mat)@((top-bottom)*.5)
        if (centre-reach>up.max(axis=0)).any()or(centre+reach<lo.min(axis=0)).any():continue
        if not ((lo<centre+reach)&(up>centre-reach)).all(axis=1).any():continue
        yield i,item,mat,origin


def actors():
    town=json.loads((ROOT/'Design/city.json').read_bytes())['objects']
    for line in OUTPUT.read_text(encoding='utf8').splitlines():
        k,*pos=line.strip(' {},').split(',')
        t=list(map(float,pos))
        town.append(dict(mesh=KIT_NAMES[int(k)],p=t[:3],yaw=t[3],roll=0,pitch=0,scale=t[4:],folder='Talus'))
    return town


def packed(boxes):
    # One mesh definition at a time. Trim broad surfaces before tracing the paths.
    key=lambda r:r[1]['mesh']
    for k,copies in groupby(sorted(boxes,key=key),key=key):
        x,q=glb(k,items[k]);q=q.reshape(-1,3)
        for number,item,t,a in copies:
            p=x@t.T+a
            yield number,item,p,q


def samples(estate):
    raised=[]
    floor=[]
    parcel=[]
    kinds=[]
    for n,origin,axes,s in houses():
        stair=np.array([p for role,i,p,_,_ in estate if role=='front' and i==n])
        eye, target=stair_view(stair,axes,s)
        for step in stair:
            for u in (-.055,0.,.055):
                for v in (-.87,-.74,-.375,0.,.375,.74,.87):
                    at=step.copy()
                    at[:2]+=s*(axes[0]*u+axes[1]*v)
                    at[2]+=.009
                    raised.append(at+[0.,0.,1.84]);floor.append(at);parcel.append(n);kinds.append('step')
                    if u==0.:
                        raised.append(eye);floor.append(at);parcel.append(n);kinds.append('eye')
    for n,(role,i,p,a,h) in enumerate(estate):
        if role not in ('landing','span','side'):continue
        for u in (-.4,0.,.4):
            for v in (-.65,-.35,0.,.35,.65):
                at=p.copy()
                at[:2]+=h[0]*u*a[0]+h[1]*v*a[1]
                at[2]+=.009
                raised.append(at+[0.,0.,1.84]);floor.append(at);parcel.append(n);kinds.append(role)
    return map(np.asarray,(raised,floor,parcel,kinds))


def check():
    estate = list(catalogue())
    boxes = list(volumes(actors(), estate))
    total = 0
    eyes,ends,parcels,kinds=samples(estate)
    bottom=np.minimum(eyes,ends)
    top=np.maximum(eyes,ends)
    for j,row,v,t in packed(boxes):
        inbounds=((bottom<=v.max(axis=0))&(top>=v.min(axis=0))).all(axis=1)
        active=np.flatnonzero(inbounds)
        if not len(active):continue
        tree=RayMeshIntersector(trimesh.Trimesh(v,t,process=False))
        x,ind,f=tree.intersects_location(eyes[active],ends[active]-eyes[active],multiple_hits=False)
        if not len(ind):continue
        idx=active[ind]
        close=np.linalg.norm(x-eyes[idx],axis=1)<np.linalg.norm(ends[idx]-eyes[idx],axis=1)
        if not np.any(close):continue
        hit=idx[close]
        total += len(hit)
        print(j, row['mesh'], dict(Counter(map(str,kinds[hit]))), 'at', np.round(x[close][0],3))
    print('Neighbouring fits',len(boxes),'rays',len(eyes),'hits',total)
    if total:
        raise ValueError('Blocked approach or sight line')


if __name__ == '__main__':
    check()
