"""Screen the Two Kingfishers against rigging, perches and the city. Moving people and boats require a game review."""
from pathlib import Path
import sys,bpy,json,math
from mathutils.bvhtree import BVHTree
from mathutils import Vector as V
from collections import Counter
sys.path.insert(0,str(Path(__file__).parent))
from halcyon_keys import PLATES,evaluate,bounds,sample
from bian_halcyon import hull,trapeze,KEELS,WATER,HINGE,HALF
from mathutils import Matrix
import numpy as np
def xyz(p):return V((p[0],-p[1],p[2]))
ROOT=Path(__file__).resolve().parents[1]
town='--city' in sys.argv
if town:
    bpy.ops.wm.open_mainfile(filepath=str(ROOT/'SourceAssets/Architecture/RainOnTheBian.blend'),load_ui=False)
else:
    bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
craft=[]
for i,p in enumerate(KEELS):
    o=hull(i).build()
    o.rotation_euler.z=-math.pi*.5
    o.location=xyz((*p,WATER))
    craft.append(o)
bar=trapeze().build()
bar.hide_render=True
bpy.context.view_layer.update()
cache={}
targets=[]
graph=bpy.context.evaluated_depsgraph_get()
for o in s.objects:
    if o.type!='MESH' or o.hide_render:continue
    if any(col.name=='River' for col in o.users_collection):continue
    M=o.matrix_world
    vs=[M@V(p) for p in o.bound_box]
    lo=[min(v[i] for v in vs) for i in range(3)]
    hi=[max(v[i] for v in vs) for i in range(3)]
    if lo[0]>12 or hi[0]<-12 or lo[1]>-37 or hi[1]<-72 or hi[2]<-2.:continue
    if o.data not in cache:cache[o.data]=BVHTree.FromObject(o,graph)
    targets.append((lo,hi,M.inverted(),cache[o.data],o.name))

def cast(a,b,margin=.004):
    d=(b-a).normalized()
    p=a+d*.064
    r=b-d*margin
    mi=[min(i,j) for i,j in zip(p,r)]
    ma=[max(i,j) for i,j in zip(p,r)]
    res=[]
    for lo,hi,T,tree,name in targets:
        if any(mi[i]>hi[i] or ma[i]<lo[i] for i in range(3)):continue
        start=T@p
        delta=T@r-start
        hit=tree.ray_cast(start,delta.normalized(),delta.length)
        if hit[0] is not None:res.append((hit[-1]/delta.length,name))
    if res:
        hit=min(res)
        return hit[0]*(r-p).length+.064,hit[1]
    return None



perch=BVHTree.FromObject(bar,graph)
def ropes(t):
    for k,o in enumerate(craft):
        row=sample(k,t)
        A=o.matrix_world @ Matrix.Translation(V(row[1:4])) @ Matrix.Rotation(-math.radians(row[0]),4,'Y')
        targets.append(((-13,-80,-2),(13,-32,9),A.inverted(),perch,'Perch%d'%k))

def main():
    proof=cast(xyz((7.267,46.744,2.137)),xyz((7.267,46.744,-1.52)))
    assert proof and 2.9<proof[0]<3.35,proof
    print('BIAN positive sample',proof)
    out=[]
    for j,row in enumerate(PLATES):
        a,z=bounds(j)
        early=Counter()
        front=Counter()
        nearest=[]
        shortest=1.e4
        for t in np.linspace(a+.001,z-.001,61):
            ropes(t)
            lens,focus,fov=evaluate(j,t)
            eye=xyz(lens)
            aim=xyz(focus)
            f=(aim-eye).normalized()
            r=f.cross(V((0.,0.,1.))).normalized()*math.tan(math.radians(fov*.5))
            up=r.cross(f)*.5625
            for u,v in ((0.,0.),(.85,.85),(-.85,.85),(.85,-.85),(-.85,-.85)):
                ray=f+r*u+up*v
                length=(aim-eye).length
                result=cast(eye,eye+ray*min(length,1.28 if u else length))
                if result is None:continue
                depth=result[0]/ray.length
                if depth<.331:
                    early[result[1]]+=1
                if not u and depth<.837*length:
                    front[result[1]]+=1
                if depth<shortest:
                    shortest=depth
                    nearest=[result[1],round(t,3),round(depth,3)]
            del targets[-2:]
        report=dict(shot=row[1],close=dict(early),centre=dict(front),nearest=nearest)
        out.append(report)
        if early or front:print('BIAN sight',j,report)
    (ROOT/'QA'/'Halcyon'/('SightTown.json' if town else 'Sight.json')).write_text(json.dumps(out,indent=2))
    print('BIAN checked',len(targets),'objects in',len(PLATES),'plates')
main()
