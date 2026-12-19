"""Editable joint study for the two dancers. The corresponding playing
parts registered by RiverParade use the same rotational centres."""
from pathlib import Path
import sys,bpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
from bian_marigold import *
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
actors={k.name:k.build() for k in author()}
def put(obj,p,rot=(0.,0.,0.),papa=None):
    obj.location=V((p[0],-p[1],p[2]))
    obj.rotation_euler=[radians(a) for a in rot]
    obj.parent=papa
    return obj
def again(n,s):
    v=actors[n]
    if s<0:
        v=v.copy()
        bpy.context.collection.objects.link(v)
    return v
def key(obj,track,index):
    for f,a in track:
        obj.rotation_euler[index]=radians(a)
        obj.keyframe_insert('rotation_euler',index=index,frame=f)
sun=actors['SunLion']
for s in (-1,1):
    p=(.224*s,.354,.128)
    iris=put(again('LionMoon',s),p,(-5.,0.,5*s),sun)
    lid=put(again('LionCloud',s),p,(-5.,0.,5*s),sun)
    ear=put(again('LionLeaf',s),(.351*s,.022,.257),(8,53*s,-s*3),sun)
    key(lid,[(1,-23),(15,-35),(21,-35),(27,84 if s>0 else -12),(34,-26),(56,-43),(60,85),(65,-26)],0)
    key(iris,[(1,0),(21,18),(33,-15),(47,15),(61,-11),(65,0)],2)
    key(ear,[(1,49*s),(27,30*s),(35,73*s),(53,40*s),(65,49*s)],1)
lip=put(actors['LionLip'],(0,.111,-.195),(8,0,0),sun)
chin=put(actors['LionFringe'],(0,.367,-.063),(-7,0,0),lip)
key(lip,[(1,7),(16,23),(24,0),(37,14),(45,7),(61,14),(65,7)],0)
key(chin,[(1,-21),(22,-9),(36,-18),(51,-25),(65,-21)],0)
for i,k in enumerate(('LionCurl','LionBoot','WheelPearl','PearlReed','LionStick','RedStaves')):
    put(actors[k],(-2.52+1.*i,0,-3.8))
def aim(a,power,size,p,c=(1,.91,.81)):
    l=bpy.data.lights.new(a,'AREA')
    l.energy=power;l.shape='DISK';l.size=size;l.color=c
    v=bpy.data.objects.new(a,l);bpy.context.collection.objects.link(v)
    v.location=p;v.rotation_euler=(-V(p)).to_track_quat('-Z','Y').to_euler()
aim('Key',96,2.2,(1.8,-2.3,1.7))
aim('Rim',108,1.6,(-1.1,1.4,1.6))
aim('Sky',52,2.2,(-2.1,-.8,.26),(.67,.81,1.))
sc=bpy.context.scene
sc.render.engine='CYCLES'
sc.cycles.samples=8
sc.cycles.use_denoising=True
sc.cycles.max_bounces=3
sc.world=bpy.data.worlds.new('Night')
sc.world.color=(.038,.053,.075)
sc.camera=bpy.data.objects.new('Gaze',bpy.data.cameras.new('Gaze'))
bpy.context.collection.objects.link(sc.camera)
sc.camera.data.lens=57
sc.camera.location=(.917,-2.254,.29)
sc.camera.rotation_euler=(V((0,-.118,0))-sc.camera.location).to_track_quat('-Z','Y').to_euler()
sc.frame_end=64;sc.render.fps=30
sc.render.resolution_x=900;sc.render.resolution_y=834
sc.frame_set(13)
sc.render.filepath='//../../QA/Kin/LionRig.png'
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'Distribution/Workshop/PaperLion.blend'))
bpy.ops.render.render(write_still=True)
