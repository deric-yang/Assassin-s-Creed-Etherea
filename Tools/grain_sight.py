"""Screen the bridge cut against actual static city meshes. Moving people and boats require a game review."""
from pathlib import Path
import sys,bpy,json,math
from mathutils.bvhtree import BVHTree
from mathutils import Vector as V
from collections import Counter
sys.path.insert(0,str(Path(__file__).parent))
from grain_edit import xyz,PLATES,evaluate,bounds,COUNT,shot,TIMES

ROOT=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(ROOT/'SourceAssets/Architecture/RainOnTheBian.blend'),load_ui=False)
s=bpy.context.scene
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
    if lo[0]>12 or hi[0]<-12 or lo[1]>38 or hi[1]<-68 or hi[2]<-2.:continue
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


def main():
    import numpy as np
    proof=cast(xyz((4.22,0.,7.)),xyz((4.22,0.,1.)))
    assert proof and 1.6<proof[0]<3.5,proof
    print('BIAN positive sample',proof)
    out=[]
    for j,row in enumerate(PLATES):
        a,z=bounds(j)
        early=Counter()
        front=Counter()
        nearest=[]
        shortest=1.e4
        for t in np.linspace(a+.001,z-.001,31):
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
        report=dict(shot=row[1],close=dict(early),centre=dict(front),nearest=nearest)
        out.append(report)
        if early or front:print('BIAN sight',j,report)
    (ROOT/'QA'/'SwiftSight.json').write_text(json.dumps(out,indent=2))
    print('BIAN checked',len(targets),'objects in',len(PLATES),'plates')
main()
