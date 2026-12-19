"""Small untextured hull studies. Uses neutral overcast light and a wet floor."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from bian_halcyon import *
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.engine='CYCLES';sc.cycles.samples=6;sc.cycles.use_denoising=True;sc.cycles.device='CPU'
sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG'
sc.world=bpy.data.worlds.new('River shade')
sc.world.color=(.089,.123,.146)
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
def point(o,p,q):
    o.location=p
    o.rotation_euler=(V(q)-V(p)).to_track_quat('-Z','Y').to_euler()
for n,p,c,e,size in [('Window',(4,-6,10),(1.,.829,.705),1282,6.),('Rim',(-1,4,8),(.662,.853,1.),1673,4.6),('Side',(-6.,-3,5),(.639,.866,1.),503.,3.)]:
    data=bpy.data.lights.new(n,'AREA');data.energy=e;data.size=size;data.color=c
    o=bpy.data.objects.new(n,data)
    sc.collection.objects.link(o);point(o,p,(-.515,0.,3.1))
ca=bpy.data.cameras.new('Lens');cam=bpy.data.objects.new('Camera',ca);sc.collection.objects.link(cam);sc.camera=cam
for i in (0,1):
    centre=Y*(i*9.14)
    obj=hull(i).build();obj.location=centre
    for k in (-1,1):
        f=wing(i,k).build()
        f.location=centre+HINGE_BIRD-Y*.193*k
        f.rotation_euler.x=-k*radians(7.3 if i else 17.6)
    r=trapeze().build();r.location=centre+Z*(HINGE-CABLE)
    r.rotation_euler.y=-.244
    r.location.x=CABLE*sin(.244)
    r.location.z=HINGE-CABLE*cos(.244)
m=Kit('Wet floor');m.box('Water',(0.,0.,-.165),(46,46,.33));m.build()
for name,px,py,p,q,lens in [
 ('Chest',858,620,(3.26,-2.754,7.956),(-.135,0.,6.945),50.),
 ('Stays',910,816,(7.813,-13.252,8.96),(-.793,0.,3.742),48.),
 ('Ladder',858,620,(6.47,6.039,2.86),(1.413,9.14,1.077),58.),
 ('Frieze',1050,530,(.983,-5.883,2.304),(-.113,.0,1.289),46.)]:
    point(cam,p,q)
    ca.lens=lens
    sc.render.resolution_x=px;sc.render.resolution_y=py
    sc.render.filepath=str(ROOT/('QA/Halcyon/'+name+'.png'))
    bpy.ops.render.render(write_still=True)
