import bpy
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
folder=ROOT/'SourceAssets/Characters/FerryRunner/Mantle'
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;s.render.fps=30
bpy.ops.import_scene.gltf(filepath=str(folder/'Tailor.glb'),bone_heuristic='BLENDER')
for obj in s.objects:
    print('ACTOR',obj.name,obj.type,tuple(round(n,4) for row in obj.matrix_world for n in row))
    if obj.type=='ARMATURE':
        print('BONES',list(obj.data.bones.keys()))
        print('ACTIVE',obj.animation_data.action.name if obj.animation_data.action else None)
        print('NLA',[(k.name,k.mute) for k in obj.animation_data.nla_tracks][:3])
    if obj.type=='MESH':
        print('MESH',len(obj.data.vertices),[m.name for m in obj.data.materials],len(obj.vertex_groups),obj.parent.name if obj.parent else None)
for a in list(bpy.data.actions)[:4]: print('ANIM',a.name,a.frame_range,[s.identifier for s in a.slots])
print('TOTAL',len(bpy.data.actions))
