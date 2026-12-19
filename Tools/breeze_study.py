"""Open four animated tabletop studies as the mechanism leaves a palm.
All parts share the axes and pin locations of the in-engine assemblies."""
from pathlib import Path
import sys,bpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
from bian_breeze import *
from math import exp
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
actors={k.name:k.build() for k in author()}

def joint(n,parent,p=(0.,0.,0.),repeat=False):
    obj=actors['Breeze'+n if n else 'PalmShell']
    if repeat:
        obj=obj.copy()
        bpy.context.collection.objects.link(obj)
    obj.location=V((p[0],-p[1],p[2]))*.01
    obj.parent=parent
    return obj
def setpose(obj,frame,p=0.,y=0.,r=0.,s=1.):
    obj.rotation_euler=[radians(a) for a in (r,-p,-y)]
    obj.scale.z=s
    for name in ('rotation_euler','scale'):obj.keyframe_insert(name,frame=frame)
def curve(t):return knot(t)**2*(3.-2.*knot(t))
def hinge(t,a,b):return curve((t-a)/(b-a))
def flash(t,c,d=.122):return exp(-((t-c)/d)**2)
def build():
    a,b,c,d=[joint('',None,(0.,(1.5-j)*19.,0.),j!=0) for j in range(4)]
    joint('Spindle',a)
    petals=joint('Petals',a,(.317,0.,12.16))
    joint('Ripples',b)
    hull=joint('Hull',b,(0.,0.,5.421))
    canvas=joint('Sail',hull,(.17,-1.57,1.25))
    book=joint('Folio',c,(0.,0.,5.))
    leaf=joint('Leaf',book,(.855,0.,0.))
    sprig=joint('Grass',book,(.569,-1.217,.512))
    head=joint('Lion',d,(0.,0.,3.07))
    upper=joint('Eye',head,(5.118,2.472,7.934))
    lower=joint('Eye',head,(5.118,-2.472,7.934),True)
    lower.scale.y=-1.
    jaw=joint('Chin',head,(1.763,0.,4.025))
    whisker=joint('Tassel',jaw,(2.109,0.,-1.832))
    for f in range(1,121):
        t=max(0.,(f-21)/30.)
        start=hinge(t,0.,.45)
        setpose(petals,f,r=13.+1550.*(1.-(1.-knot(t/2.876))**3))
        setpose(hull,f,y=6.*start*sin(7.*t),r=6.5*start*sin(t*5.63))
        setpose(canvas,f,s=.105+.895*hinge(t,0.,1.12))
        setpose(book,f,p=7.)
        setpose(leaf,f,y=177.*hinge(t,0.,1.06))
        setpose(sprig,f,r=-12.*sin(7.*t)*start,s=.008+.992*hinge(t,.732,1.522))
        sprig.hide_render=sprig.hide_viewport=t<.763
        for attr in ('hide_render','hide_viewport'):sprig.keyframe_insert(attr,frame=f)
        setpose(head,f,p=6.*start*sin(6.4*t),y=7.*start*sin(4.428*t),r=4.*sin(7*t)*start)
        opened=.061+.939*hinge(t,.16,.572)
        setpose(upper,f,s=opened*(1.-.92*max(flash(t,1.108),flash(t,2.529))))
        setpose(lower,f,s=opened*(1.-.92*max(flash(t,1.162),flash(t,1.638),flash(t,2.486))))
        for part in (upper,lower):
            part.hide_render=part.hide_viewport=part.scale.z<.181
            for attr in ('hide_render','hide_viewport'):part.keyframe_insert(attr,frame=f)
        setpose(jaw,f,p=-start*(5.5-5.5*cos(t*8.91)))
        setpose(whisker,f,p=22.+start*(14.+11.*sin(t*8.51)),r=17.*start*sin(7.*t))
def aim(a,power,size,p,c=(1,.91,.81)):
    l=bpy.data.lights.new(a,'AREA')
    l.energy=power;l.shape='DISK';l.size=size;l.color=c
    v=bpy.data.objects.new(a,l);bpy.context.collection.objects.link(v)
    v.location=p;v.rotation_euler=(-V(p)).to_track_quat('-Z','Y').to_euler()
build()
aim('Key',10,.52,(.59,-.6,.71))
aim('Rim',12,.47,(-.33,.4,.5))
aim('Sky',6,.48,(-.714,-.24,.33),(.67,.81,1.))
sc=bpy.context.scene
sc.render.engine='CYCLES'
sc.cycles.samples=8
sc.cycles.use_denoising=True
sc.cycles.max_bounces=3
sc.world=bpy.data.worlds.new('Night')
sc.world.color=(.021,.031,.051)
sc.camera=bpy.data.objects.new('Gaze',bpy.data.cameras.new('Gaze'))
bpy.context.collection.objects.link(sc.camera)
sc.camera.data.lens=62
sc.camera.location=(1.438,.016,.25)
sc.camera.rotation_euler=(V((0,0,.083))-sc.camera.location).to_track_quat('-Z','Y').to_euler()
sc.frame_end=120;sc.render.fps=30
sc.render.resolution_x=1680;sc.render.resolution_y=528
for i,title in [(1,'捧出'),(21,'吹气'),(54,'眨眼'),(68,'展帆'),(100,'余风')]:
    sc.timeline_markers.new(title,frame=i)
sc.frame_set(66)
sc.render.filepath='//../../QA/Kin/Breeze'
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':area.spaces.active.region_3d.view_perspective='CAMERA'
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'Distribution/Workshop/RiverBreeze.blend'))
for f in (66,4,37):
    sc.frame_set(f)
    sc.render.filepath=f'//../../QA/Kin/Breeze{f:03d}.png'
    bpy.ops.render.render(write_still=True)
