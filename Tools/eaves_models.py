"""Read-only, front-three-quarter Tripo review with Blender 4.5. Do not edit source files."""
import bpy, sys, mathutils
from pathlib import Path
base=Path(__file__).resolve().parents[1]
keys=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.engine='CYCLES'
sc.cycles.samples=4
sc.cycles.use_denoising=True
sc.cycles.max_bounces=2
sc.render.resolution_x=360*len(keys)
sc.render.resolution_y=554
sc.render.resolution_percentage=100
sc.world=bpy.data.worlds.new('Studio')
sc.world.color=(.48,.51,.54)
sc.view_settings.view_transform='AgX'
for n,key in enumerate(keys):
    folder=base/'SourceAssets/Characters'/key
    path=folder/'rig.glb'
    if not path.exists():path=folder/'model.glb'
    bpy.ops.object.select_all(action='DESELECT')
    bpy.ops.import_scene.gltf(filepath=str(path))
    items=list(bpy.context.selected_objects)
    pts=[m.matrix_world@mathutils.Vector(p) for m in items if m.type=='MESH' for p in m.bound_box]
    minp=mathutils.Vector(map(min, zip(*pts)))
    maxp=mathutils.Vector(map(max, zip(*pts)))
    span=maxp-minp
    scale=min(2.08/span.z,1.436/max(span.x,span.y))
    par=bpy.data.objects.new(key,None)
    sc.collection.objects.link(par)
    for m in items:
        if not m.parent:m.parent=par
    par.scale=(scale,)*3
    par.rotation_euler[2]=-1.35
    par.location=mathutils.Vector(((n-(len(keys)-1)/2)*1.66,0,1.15))-(minp+maxp)*.5*scale
    print('MODEL', key,span,[(m.name,len(m.data.bones)) for m in items if m.type=='ARMATURE'])
for xyz,power,size in [((-2.1,-5,5.6),360,3),((3.5,-4,2.8),190,2),((0,2,4),430,3)]:
    bpy.ops.object.light_add(type='AREA',location=xyz)
    ob=bpy.context.object
    ob.rotation_euler=(mathutils.Vector((0,0,1))-ob.location).to_track_quat('-Z','Y').to_euler()
    ob.data.energy=power
    ob.data.size=size
bpy.ops.object.camera_add(location=(0,-9,1.7))
cam=sc.camera=bpy.context.object
cam.rotation_euler=(mathutils.Vector((0,0,1.15))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.type='ORTHO'
cam.data.ortho_scale=max(2.55,1.66*len(keys))
sc.render.filepath=str(base/'QA/Eaves'/('Study'+keys[0]+'.png'))
bpy.ops.render.render(write_still=True)
