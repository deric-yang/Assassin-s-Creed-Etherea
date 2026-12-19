"""Check camera to shoulder and head rays against real static meshes before shooting."""
from pathlib import Path
import sys,bpy,json,math
from mathutils.bvhtree import BVHTree
from mathutils import Vector as V
from collections import Counter
sys.path.insert(0,str(Path(__file__).parent))
import watch_edit as edit

ROOT=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(ROOT/'SourceAssets/Architecture/RainOnTheBian.blend'),load_ui=False)
s=bpy.context.scene
cache={}
targets=[]
graph=bpy.context.evaluated_depsgraph_get()
for o in s.objects:
    if o.type!='MESH' or o.hide_render:continue
    M=o.matrix_world
    vs=[M@V(p) for p in o.bound_box]
    lo=[min(v[i] for v in vs) for i in range(3)]
    hi=[max(v[i] for v in vs) for i in range(3)]
    if lo[0]>47 or hi[0]<7 or lo[1]>55 or hi[1]<7 or hi[2]<.77:continue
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
    if res:return min(res)[1]
    return None

def main():
    import numpy as np
    truth=np.load(ROOT/'QA/WatchTruth.npz')
    joints=list(map(str,truth['bones']))
    head=joints.index('Head')
    samples=[]
    for i in range(1,edit.COUNT+1):
        t=(i-edit.RIDE)/30.
        eye,target,fov,_=edit.camera(i)
        body,shaft,hand,wheel,*_=edit.rigging(t)
        if t>=6.:body=edit.END
        face=body+edit.Z*1.59
        if 0<=i-edit.RIDE<=180:face=V(truth['keypoints'][i-edit.RIDE,head])
        focus=face if i<=edit.RIDE+180 else wheel
        below=focus-edit.Z*.38 if i<=edit.RIDE+180 else hand+edit.Y*edit.cable.HALF
        if i<edit.CUT:
            # In the first insert the targets are the boss and the wood.
            tilt,p,_=edit.ring(0. if i==26 else (i-1)/30.-.813)
            from mathutils import Quaternion
            focus=edit.CAST_AT+Quaternion((1,0,0),tilt)@V((0,.531,-.989))
            below=p
        z=(target-eye).normalized()
        x=z.cross(edit.Z).normalized()
        y=x.cross(z)
        off=focus-eye
        half=off.dot(z)*math.tan(math.radians(fov)/2.)
        a=(off.dot(x)/half+1)*.5
        b=(1.-off.dot(y)/half*16./9.)*.5
        samples.append(dict(frame=i,x=round(a,5),y=round(b,5),head=cast(eye,focus),
           chest=cast(eye,below),near=cast(eye,eye+z*.621)))
    report={}
    for key,ss in [('strike',samples[:edit.CUT-1]),('ring',samples[edit.CUT-1:edit.RIDE-1]),('ride',samples[edit.RIDE-1:edit.RIDE+180]),('return',samples[edit.RIDE+180:])]:
        spec={}
        for item in ('head','chest','near'):
            names=Counter(q[item] for q in ss if q[item])
            spec[item]={n:[v,min(q['frame'] for q in ss if q[item]==n),max(q['frame'] for q in ss if q[item]==n)] for n,v in names.items()}
        for c in ('x','y'):spec[c]=[min(q[c] for q in ss),max(q[c] for q in ss)]
        report[key]=spec
        print('BENT',key,spec,flush=True)
    data=dict(summary=report,meshes=len(targets),samples=samples)
    (ROOT/'QA/WatchSight.json').write_text(json.dumps(data,indent=1))
    for name,spec in report.items():
        assert all(not spec[k] for k in ('head','chest','near')),(name,spec)
        assert all(.085<a<=b<.915 for a,b in [spec['x'],spec['y']]),(name,spec)
main()
