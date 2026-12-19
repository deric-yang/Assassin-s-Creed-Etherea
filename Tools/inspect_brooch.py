"""Inspect the rain cape on an already saved rehearsal without changing it."""
import bpy,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
path=root/'Distribution/Workshop/Kingfishers.blend'
bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False)
sc=bpy.data.scenes['Two Kingfishers']
bpy.context.window.scene=sc
def coords(v):
    return ' '.join('%.4f'%x for x in v)
for tag in ['B222','Rain cape']:
    o=sc.objects[sc[tag]]
    print(tag,o.name,o.parent,o.parent_type,o.parent_bone,o.hide_viewport,o.hide_render,o.users_collection)
    print('basis',coords(o.matrix_basis.translation),'loc',coords(o.location),'delta',coords(o.delta_location),'par',coords(o.matrix_parent_inverse.translation))
tailor=sc.objects[sc['B222']]
cape=sc.objects[sc['Rain cape']]
for k in [2,1,302,805,1119,1140]:
    sc.frame_set(k)
    dg=bpy.context.evaluated_depsgraph_get()
    dg.update()
    for kind,rig,rain in [('base',tailor,cape),('dg',tailor.evaluated_get(dg),cape.evaluated_get(dg))]:
        socket=rig.matrix_world@rig.pose.bones['spine_03'].head
        here=rain.matrix_world.translation
        print(k,kind,'socket',coords(socket),'cape',coords(here),'delta',coords(here-socket))
