"""Blender Workbench views for carvings and clearances. They are not UE renders."""
from pathlib import Path
import sys,bpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
from bian_mesh import V,ROOT
import mountain as t
import bian_pageant as parts

bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.engine='BLENDER_WORKBENCH'
scene.render.resolution_x=1232
scene.render.resolution_y=756
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.display.render_aa='8'
sh=scene.display.shading
sh.light='STUDIO'
sh.color_type='MATERIAL'
sh.background_type='WORLD'
sh.show_cavity=True
sh.cavity_type='BOTH'
sh.show_specular_highlight=True
sh.show_shadows=True
sh.show_object_outline=False
scene.world=bpy.data.worlds.new('Survey')
scene.world.color=(.066,.084,.106)
def flip(x,y,z):return V((x,-y,z))
seen=[]
for kit in parts.author():
    atlas=dict(t.PARTS,**t.MOTION)
    if kit.name not in atlas:continue
    o=kit.build()
    x,y,z=atlas[kit.name]
    o.location=flip(x,y-36,z)
    seen.append(kit.name)
print('Assembled',seen)
bpy.ops.object.camera_add()
cam=bpy.context.object
scene.camera=cam
views={
 'Crest':((113.918,-.414,12.769),(120.34,0.,12.225),31),
 'Horse':((116.591,.147,12.516),(119.34,0.,12.246),44),
 'Face':((91.,-.16,6.432),(119.23,0,7.684),34),
 'Climb':((109.911,13.047,2.138),(121.93,6.53,5.117),27),
 'Below':((113.21,1.298,1.73),(119.42,-.09,3.64),21),
 'Gallery':((125.896,8.746,6.661),(123.053,1.214,6.081),24),
 'Gates':((129.916,-3.71,2.21),(117.878,-.496,2.319),26),
 'Animal':((113.848,1.293,6.011),(117.597,2.983,6.647),38),
 'Mask':((113.04,3.218,6.24),(117.482,2.92,6.687),35),
 'Jaws':((116.04,6.019,6.45),(117.753,3.073,6.722),32),
 'Tree':((105.19,4.468,12.39),(118.154,0,10.79),33),
 'Pool':((113.729,4.637,1.672),(116.48,2.971,.411),29),
 'Rack':((123.922,4.239,6.246),(121.244,2.986,6.282),24),
 'Spout':((113.802,-.14,1.758),(118.957,.31,6.035),15),
 'Lift':((119.896,5.345,6.548),(120.693,3.136,6.398),25),
 'Well':((118.039,-.113,1.787),(120.311,2.75,1.833),22),
 'Bearing':((123.534,1.879,6.713),(121.624,2.916,6.19),28)}
keys=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
for name in keys or list(views):
    eye,focus,lens=views[name]
    cam.location=flip(*eye)
    cam.rotation_euler=(flip(*focus)-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.lens=lens
    cam.data.clip_start=.035
    scene.render.filepath=str(ROOT/'QA'/('Feast'+name+'.png'))
    bpy.ops.render.render(write_still=True)
