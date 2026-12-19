"""Test the portable .blend, including NLA playback and per-object fitted mesh transforms."""
from pathlib import Path
import bpy,sys,json,hashlib,numpy as np
from mathutils import Vector as V
from mathutils.kdtree import KDTree
root=Path(__file__).resolve().parents[1]
f=root/'Distribution/Workshop/NightPost.blend'
facts=json.loads(f.with_suffix('.json').read_text())
assert facts['sha256']==hashlib.sha256(f.read_bytes()).hexdigest()
bpy.ops.wm.open_mainfile(filepath=str(f))
s=bpy.context.scene
images=[i for i in bpy.data.images if i.source=='FILE' and i.name not in ['Render Result','Viewer Node']]
assert len(images)>=5 and all(i.packed_file for i in images),[i.name for i in images]
truth=np.load(root/'QA/PostTruth.npz')
frames,joints,heads,hat,case=[truth[key] for key in ['frames','joints','heads','hat','case']]
rig=bpy.data.objects['Courier']
tube=bpy.data.objects['DispatchCase']
cap=bpy.data.objects['Split bamboo and lacquer']
assert len(rig.animation_data.nla_tracks[0].strips)==len(s.timeline_markers)==25
assert s.frame_end==facts['end']
refs={}
def error(obj,tgt,graph):
    ob=obj.evaluated_get(graph)
    if obj.name not in refs:
        tree=KDTree(len(ob.data.vertices))
        for v in ob.data.vertices:tree.insert(ob.matrix_world@v.co,v.index)
        tree.balance()
        pts=[tree.find(V(p))[1] for p in tgt]
        refs[obj.name]=pts
    points=np.array([tuple(ob.matrix_world@ob.data.vertices[i].co) for i in refs[obj.name]])
    return np.max(np.linalg.norm(points-tgt,axis=1))*100
worst={}
for i,frame in enumerate(frames):
    s.frame_set(int(frame))
    graph=bpy.context.evaluated_depsgraph_get()
    actor=rig.evaluated_get(graph)
    loc=np.array([tuple(actor.matrix_world@actor.pose.bones[str(b)].head) for b in joints])
    dist=np.linalg.norm(loc-heads[i],axis=1)*100.
    errs={'joints':float(max(dist)),'hat':float(error(cap,hat[i],graph))}
    hidden=facts['frames']['Gather'][0]+38<=frame<facts['frames']['Pass'][0]+21
    assert hidden==tube.hide_render==tube.hide_viewport,(frame,hidden,tube.hide_render,tube.hide_viewport)
    if not hidden:errs['case']=float(error(tube,case[i],graph))
    for k,v in errs.items():
        if k not in worst or v>worst[k]['cm']:worst[k]=dict(cm=round(v,7),frame=int(frame),bone=str(joints[dist.argmax()]))
summary=dict(joint_checks=int(len(frames)*len(joints)),poses=len(frames),worst=worst,images=[i.name for i in images],frames=s.frame_end)
print('BLENDER RIG QA',summary,flush=True)
(root/'QA/PostVerified.json').write_text(json.dumps(summary,indent=2))
assert max(v['cm'] for v in worst.values())<.1,worst
