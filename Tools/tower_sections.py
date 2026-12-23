"""Measure the architecture after export, independent of an Unreal movement pass.

Match the nearest pan (or cap tile) and slope contact at a set of stations
between hip rolls. Decorative finials are deliberately outside this sample.
The three test rays through each doorway start inside the court, not the street.
"""
import argparse
from functools import lru_cache
import json
import numpy as np
import trimesh
from cart_envelope import ROOT, data, transform
from loft_lens import RayMeshIntersector
from tower_forms import ledges, point, sector, radius, PREFIX
from sutra_plan import COURTS, LIFT, PLINTH
from precincts import PINNACLE, BASE


@lru_cache(maxsize=2)
def surface(name):
    mesh=trimesh.load(ROOT/'SourceAssets'/'Architecture'/('SM_'+name+'.glb'),force='mesh',process=False)
    mesh.vertices=mesh.vertices[:,[0,2,1]]
    return RayMeshIntersector(mesh)


def compare(tree,xyz,offset):
    # Pick the surface following the sculpted pan, not an overhanging rafter,
    # corner bell, lantern, bracket or railing.
    x=np.asarray(xyz)
    d=np.zeros_like(x);d[:,2]=-1.
    points,ix,_=tree.intersects_location(x+[0.,0.,.216],d,multiple_hits=True)
    delta=points[:,2]-x[ix,2]
    index=np.argsort(abs(delta-offset))[::-1]
    out=np.full(len(x),np.inf)
    out[ix[index]]=delta[index]
    return out


def check(verify):
    current=data('Design/city.json')['objects']
    assert not any(o['mesh']=='SutraHall' for o in current)
    report={}
    collision=surface('SlopeContact')
    for k,(prefix,site) in enumerate(zip(PREFIX,(*COURTS,PINNACLE),strict=True)):
        ribs=0
        top=BASE if k==3 else 0.
        arrays=[]
        for j in range(7):
            key=prefix+('Crown' if j==6 else 'Ring'+str(j))
            world_z=top+PLINTH+LIFT*j
            instance,=[o for o in current if o['mesh']==key]
            assert np.allclose(instance['p'],(*site[:2],world_z),atol=.002),instance
            assert np.allclose(transform(instance)@np.array([1.,0.,0.]),
                               np.array(point(site,(1.,0.,0.)))-np.array([*site[:2],0.]),atol=.002),instance
            visible=surface(key)
            if j==0:
                door=np.array([(radius(k,0)+1.26,y,z) for y in (-1.263,0.,1.263) for z in (.101,1.31,2.63)])
                d=np.zeros_like(door);d[:,0]=-1.
                p,i,_=visible.intersects_location(door,d,multiple_hits=False)
                if len(i) and np.min(door[i,0]-p[:,0])<2.51:raise ValueError(('lintel',key,p.tolist()))
            for sweep in ledges(k,j):
                ribs+=1
                n,edge,root=sweep[:3]
                if j==5:
                    # Include the ridge ornaments and the gallery floor depth.
                    height=max(sweep[3]+sweep[4],sweep[3]+sweep[5])
                    assert height+.24<LIFT-.246,(key,height)
                tstop=.853 if j==6 else min(.803,(edge-radius(k,j)-.275)/(edge-root))
                points=[sector(sweep,i,t,u) for i in range(n) for t in (.088,.25,.39,tstop)
                        for u in (.089,.217,.419,.50,.612,.773,.908)]
                scene=np.array([point(site,p)for p in points])+np.array([0.,0.,world_z])
                a=compare(visible,points,.012)
                b=compare(collision,scene,.067)
                arrays.extend(zip(a,b))
        tiles,contact=np.array(arrays).T
        ok=np.isfinite(tiles)&np.isfinite(contact)
        valid=np.flatnonzero(ok)
        cm=100.*(contact[ok]-tiles[ok])
        metrics=dict(courses=ribs,samples=len(tiles),missing=int((~ok).sum()),
                     high_cm=round(float(np.max(cm)),3),low_cm=round(float(np.min(cm)),3),
                     delta99_cm=round(float(np.quantile(np.abs(cm),.99)),3),
                     contact_cm=round(100.*float(np.max(np.abs(contact[valid]-.067))),3))
        print(prefix,metrics,flush=True)
        report[prefix]=metrics
        if verify:
            assert ok.all() and metrics['delta99_cm']<10 and metrics['contact_cm']<4.5,metrics
    assert len(set(item['courses'] for item in report.values()))==4
    (ROOT/'QA'/'TowerExports.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--check',action='store_true')
    check(cli.parse_args().check)
