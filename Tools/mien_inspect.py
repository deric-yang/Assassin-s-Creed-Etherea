"""Audit the combined glTF as seen by the modelling application."""
import bpy,sys,numpy as np
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.fps=60
name=sys.argv[-1]
p=ROOT/'QA/Mien/Stage'/(name+'.glb')
bpy.ops.import_scene.gltf(filepath=str(p),bone_heuristic='BLENDER')
for obj in sc.objects:
    print(obj.name,obj.type,obj.location[:],obj.dimensions[:])
    if obj.type=='ARMATURE':
        print('Head',(obj.matrix_world@obj.pose.bones['Head'].head)[:])
    if obj.type=='MESH' and len(obj.data.vertices)>1000:
        print('mesh',len(obj.data.vertices),list(obj.data.uv_layers.keys()),list(obj.data.shape_keys.key_blocks.keys()))
        print('first',obj.data.vertices[0].co[:],obj.data.uv_layers[0].data[0].uv[:],obj.data.uv_layers[2].data[0].uv[:])
        print('material',[(k.name,str(k.type)) for k in obj.active_material.node_tree.nodes])
        print('material images',[(k.name,str(k.size[:])) for k in bpy.data.images])
print('actions',[(a.name,a.frame_range[:]) for a in bpy.data.actions])
