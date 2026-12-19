"""Render a measured Blender study, not an Unreal gameplay screenshot."""
from pathlib import Path
import bpy,math,sys,json
from mathutils import Vector as V
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
from bian_mesh import OUT,ROOT,material
code=sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else 'Front'
bpy.ops.wm.open_mainfile(filepath=str(OUT/'Joinery.blend'),load_ui=False)
sc=bpy.context.scene
all={o.name:o for o in sc.objects if o.type=='MESH'}
for o in sc.objects:o.hide_render=True
def mesh(name,p,yaw=0,s=(1,1,1)):
    o=all['SM_'+name].copy()
    sc.collection.objects.link(o)
    o.hide_render=False
    o.location=(p[0],-p[1],p[2]);o.rotation_euler[2]=-math.radians(yaw);o.scale=s
    return o
def slab(key,p,dim):
    bpy.ops.mesh.primitive_cube_add(size=1,location=(p[0],-p[1],p[2]))
    o=bpy.context.object
    o.dimensions=dim
    o.data.materials.append(material(key))
def light(p,power=96):
    bpy.ops.object.light_add(type='POINT',location=(p[0],-p[1],p[2]))
    a=bpy.context.object.data
    a.energy=power;a.shadow_soft_size=.52;a.color=(1,.41,.135)
def aim(p,t,lens=42):
    bpy.ops.object.camera_add(location=(p[0],-p[1],p[2]))
    cam=bpy.context.object;sc.camera=cam
    cam.rotation_euler=(V((t[0],-t[1],t[2]))-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.lens=lens;cam.data.clip_end=620
def world():
    bpy.ops.object.light_add(type='SUN')
    l=bpy.context.object;l.data.energy=1.46;l.data.angle=.42;l.data.color=(.86,.925,1)
    l.rotation_euler=(math.radians(25),math.radians(50),math.radians(21))
    sc.world=bpy.data.worlds.new('Cloud canopy');sc.world.use_nodes=True
    sc.world.node_tree.nodes.get('Background').inputs['Color'].default_value=(.47,.6,.78,1)
    sc.world.node_tree.nodes.get('Background').inputs['Strength'].default_value=.78
    sc.view_settings.view_transform='AgX'
    sc.view_settings.look='AgX - Medium High Contrast'
    sc.view_settings.exposure=.35
    sc.render.engine='CYCLES'
    sc.cycles.device='CPU'
    sc.cycles.samples=6
    sc.cycles.max_bounces=3;sc.cycles.diffuse_bounces=1
    sc.cycles.use_denoising=True
    sc.render.resolution_x=1360;sc.render.resolution_y=840;sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG'
    sc.render.filepath=str(ROOT/'QA'/('Study_'+code+'.png'))
if code=='Front':
    for i,(k,l,X) in enumerate([(0,1,.25),(1,2,0),(3,1,.4),(4,2,-.2)]):
        y=8.72*(i-1)
        mesh('Shop'+str(l)+'_'+str(k),(X,y,0))
        for side in [-1,1]:light((X+4.6,y+3.4*side,2.201),82)
        light((X+3.03,y+2.66,1.985),52)
    mesh('Stall2',(7.2,4.2,0),-19)
    mesh('Stall0',(7.6,-7.8,0),-17)
    mesh('Stall3',(8.7,10.1,0),0)
    mesh('TeaTable',(5.89,.432,0))
    mesh('Beacon',(8.2,-2.7,0),34)
    mesh('Store',(5.46,-4.4,0))
    mesh('Jars',(5.46,6.2,0))
    slab('Street',(0,0,-.25),(100,100,.5))
    aim((18.5,-10.3,5.4),(1.86,1.86,4.62),36)
elif code=='Gate':
    mesh('Gate',(0,0,0));slab('Brick',(0,0,-4.5),(8,135,9))
    aim((-20,-23,12.5),(0,0,5.4),33)
elif code=='Bridge':
    mesh('Rainbow',(0,0,0));slab('Water',(0,0,-2.09),(100,100,.48))
    mesh('Barge',(1.9,-15,-1.84),90)
    for x in [-25,25]:slab('Brick',(x,0,-2),(24,100,4))
    aim((-15,-27,5.6),(0,0,2.24),34)
world()
bpy.ops.render.render(write_still=True)
