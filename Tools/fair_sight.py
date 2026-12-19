"""Trace what covers each part of the frame in the portable Lantern Mountain scene."""
from pathlib import Path
import bpy,sys,json
from mathutils import Vector as V
from collections import Counter
root=Path(__file__).resolve().parents[1]
args=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.open_mainfile(filepath=str(root/'Distribution/Workshop'/f'{args[0]}.blend'),load_ui=False)
sc=bpy.data.scenes['Lantern Mountain']
bpy.context.window.scene=sc
results={}
for step in args[1:]:
    sc.frame_set(int(step))
    graph=bpy.context.evaluated_depsgraph_get()
    lens=sc.camera.evaluated_get(graph)
    origin=lens.matrix_world.translation.copy()
    R=lens.matrix_world.to_3x3()
    ratio=sc.render.resolution_y/sc.render.resolution_x
    k=18./lens.data.lens
    rows=[]; close=[]
    for y in range(-8,9):
        line=[]
        for x in range(-14,15):
            d=(R@V((x/15*k,y/9*k*ratio,-1.))).normalized()
            hit,p,n,i,obj,_=sc.ray_cast(graph,origin+d*.034,d,distance=31.)
            key='.'
            if hit:
                mat=obj.material_slots[obj.data.polygons[i].material_index].material if obj.material_slots else None
                key=obj.name+' / '+(mat.name if mat else 'bare')
                dist=(p-origin).length
                if dist<1.:close.append(key)
                if x==0 and y==-6:print('Low edge',step,key,tuple(p),dist,flush=True)
            line.append(key)
        rows.append(line)
    results[step]=dict(camera=lens.name,close=Counter(close),rows=rows)
    if close:print('Near lens',step,Counter(close),flush=True)
(root/'QA/FairSight.json').write_text(json.dumps(results,indent=1))
