"""Measure each beam against the actual triangulated tiles in Blender.
Run with blender -b --factory-startup --python-exit-code 4 -P Tools/check_bays.py.
"""
import sys
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path(__file__).resolve().parent))
import bian_precincts as halls
from unittest.mock import patch

class Measured(halls.FittedKit):
    def patch(self,key,*args,**options):
        first=len(self.f)
        super().patch(key,*args,**options)
        if key=='Tile':
            self.group['Tile skin faces'].extend(range(first,len(self.f)))


def clearance(name):
    with patch.object(halls,'FittedKit',Measured):
        kit=halls.building(name)
    # Surface panels are smooth Tile quads on the Eaves / Gable sheets.
    # The turned cover tiles and ridge ornaments must not count as shelter.
    panels=set(kit.group['Tile skin faces'])
    timber=set(kit.group['Purlins and struts'] or kit.group['Purlins and beams'])
    battens=set(kit.group['Hip rafters'])
    assert panels and timber and battens
    timber.update(battens)
    skin=[]
    skeleton=[]
    v=[Vector(p) for p in kit.v]
    for i,f in enumerate(kit.f):
        if i in panels:
            skin.append(f)
        if f[0] in timber:
            skeleton.append(f)
    assert len(skin)>180 and skeleton, (name,len(skin),len(skeleton))
    roof=BVHTree.FromPolygons(v,skin,epsilon=.00008)
    least=float('inf')
    highest=None
    count=through=0
    def scan(p):
        nonlocal least,highest,count,through
        # Adjacent patches share edges. Test just inside a cell, not along
        # a shared edge where an exactly vertical ray grazes a triangle.
        hit,_,_,_=roof.ray_cast((p.x+.00017,p.y-.00009,48.),(0.,0.,-1.),60.)
        if hit is None:
            raise ValueError((name,'No tile above',tuple(p)))
        d=hit.z-p.z
        count+=1
        if d<0:through+=1
        if d<least:least,highest=d,p
    for j in sorted(timber):scan(v[j])
    for f in skeleton:
        a=[v[j] for j in f]
        scan(sum(a,Vector())/len(a))
        for p,q in zip(a,a[1:]+a[:1]):
            n=1+int((q-p).length/.18)
            for i in range(1,n):scan(p.lerp(q,i/n))
    print('BAY',name,'probes',count,'above',through,'least %.3f m'%least,tuple(round(k,3) for k in highest))
    return count,through,least

if __name__=='__main__':
    rows=[clearance(h) for h in halls.pl.HALLS]
    print('BAYS',len(rows),sum(r[0] for r in rows),'above',sum(r[1] for r in rows),'minimum',min(r[2] for r in rows),flush=True)
    assert len(rows)==10 and min(r[2] for r in rows)>.075
