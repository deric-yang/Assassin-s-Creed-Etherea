"""Single use studio lighting for the floating wish models."""
import bpy,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from bian_wishes import author,V,ROOT
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
for i,model in enumerate(author()):
    item=model.build()
    item.location=(0.,(.5-i%2)*.635,(.5-i//2)*.655)
scene.render.engine='CYCLES'
scene.cycles.samples=6
scene.cycles.use_denoising=True
scene.cycles.device='CPU'
scene.world=bpy.data.worlds.new('Dusk paper')
scene.world.color=(.027,.041,.065)
scene.render.resolution_x=scene.render.resolution_y=1024
scene.render.resolution_percentage=100
def place(label,spot,look,kind='AREA'):
    data=bpy.data.cameras.new(label) if kind=='CAMERA' else bpy.data.lights.new(label,kind)
    obj=bpy.data.objects.new(label,data)
    scene.collection.objects.link(obj)
    obj.location=spot
    obj.rotation_euler=(V(look)-V(spot)).to_track_quat('-Z','Y').to_euler()
    return obj
for spot,colour,energy in [((-1.,1.,1.9),(1,.826,.71),41.),((1.,-1.7,1.7),(.573,.813,1),85.),((-1.,-.8,.4),(.35,.47,.8),19.)]:
    light=place('Dawn',spot,(0,0,.2)).data
    light.energy=energy
    light.color=colour
    light.shape='DISK'
    light.size=1.7
scene.camera=place('Paper grain',(-9.,1.41,2.31),(0.,0.,.226),'CAMERA')
scene.camera.data.type='ORTHO'
scene.camera.data.ortho_scale=1.376
scene.render.filepath=str(ROOT/'QA'/'LitWishes.png')
bpy.ops.render.render(write_still=True)
