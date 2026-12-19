"""Reload authored files in a fresh Blender process. Report any unlinked action or texture."""
import sys,bpy,json
from pathlib import Path
p=Path(__file__).resolve().parent
sys.path.insert(0,str(p))
import grain_edit as g
slug=sys.argv[sys.argv.index('--')+1]
bpy.ops.wm.open_mainfile(filepath=str(p.parent/'Distribution'/'Workshop'/(slug+'.blend')),load_ui=False)
sc=bpy.data.scenes[g.NAME]
print('STAGE',bpy.context.scene.name,sc.name,[s.name for s in bpy.data.scenes])
bpy.context.window.scene=sc
print('ACTIVE',bpy.context.scene.name,sc.frame_start,sc.frame_end,len(sc.view_layers))
print('CHILDREN',[(ob.name,ob.hide_viewport,ob.hide_render) for ob in sc.collection.children if 'Swift' in ob.name])
o=sc.objects[sc['hull']]
print('HULL',o.name,o.hide_viewport,o.hide_render,o.visible_get(),len(o.animation_data.action.fcurves))
print('AUDIO',len(sc.sequence_editor.strips),[(t.name,t.sound.packed_file is not None) for t in sc.sequence_editor.strips])
for k in (1,711,1184):
    sc.frame_set(k)
    print('BEFORE',sc.frame_current,list(o.location),list(o.matrix_world.translation),sc.camera.name,list(sc.camera.matrix_world.translation))
    bpy.context.view_layer.update()
    print('AFTER',sc.frame_current,list(o.location),list(o.matrix_world.translation),sc.camera.name,list(sc.camera.matrix_world.translation))
print('TEST',g.verify())
