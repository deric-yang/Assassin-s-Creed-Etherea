"""Compose a linked, fully editable Blender city from the same placement plan as the Unreal workshop."""
from pathlib import Path
import bpy,math,sys,json
from mathutils import Vector as V, Euler
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
from bian_mesh import OUT,ROOT,material,Kit
from placement import Layout,Scheme,store,EFFECTS,describe
import canal
bpy.ops.wm.open_mainfile(filepath=str(OUT/'Joinery.blend'),load_ui=False)
bpy.context.preferences.filepaths.save_version=0
library=bpy.context.scene
library.name='Joinery'
scene=bpy.data.scenes.new('Rain on the Bian')
bpy.context.window.scene=scene
catalog={o.name[3:]:o for o in library.objects if o.type=='MESH'}
folders={}
def collect(group):
    if group not in folders:
        parent=collect(group.rsplit('/',1)[0]) if '/' in group else scene.collection
        folder=bpy.data.collections.new(group.split('/')[-1])
        parent.children.link(folder);folders[group]=folder
    return folders[group]
def point(t):return V((t[0],-t[1],t[2]))
def pose(o,p,yaw=0,pitch=0,roll=0,scale=1):
    o.location=point(p)
    o.rotation_euler=Euler(tuple(map(math.radians,(roll,-pitch,-yaw))),'XYZ')
    o.scale=scale if isinstance(scale,(tuple,list)) else (scale,scale,scale)
def add(mesh,p,yaw=0,pitch=0,roll=0,scale=1,folder='River',**other):
    o=catalog[mesh].copy()
    o.name=mesh
    pose(o,p,yaw,pitch,roll,scale)
    collect(folder).objects.link(o)
    return o
town=Layout()
layout=Scheme(town)
store(layout)
from gate_hang import lamps
pendants=list(lamps())
for key,x,y,z,*_ in pendants:add(key,(x,y,z),folder='Walls/Moving lanterns')
primitives={}
for b in town.boxes:
    if not b['dress']:continue
    key=b['mat']
    if key not in primitives:
        k=Kit(key)
        k.box(key,(0,0,0),(1,1,1))
        obj=k.build()
        primitives[key]=obj.data
        bpy.data.objects.remove(obj,do_unlink=True)
    o=bpy.data.objects.new(b['name'],primitives[key])
    pose(o,b['p'],b['yaw'],b['pitch'],scale=b['size'])
    collect('Foundations').objects.link(o)
for row in layout.things:
    if row['mesh'] not in EFFECTS:add(**row)
import dye_yard as dy
yaw=math.radians(-6.)
sx,sy=-2.796,.43
bow=V(dy.BARGE)+V((sx*math.cos(yaw)-sy*math.sin(yaw),sx*math.sin(yaw)+sy*math.cos(yaw),.733))
d=V(dy.EYE)-bow
add('Painter',tuple(bow),canal.heading(tuple(bow),dy.EYE),
    math.degrees(math.asin(d.z/d.length)),0,(d.length,1,1),'River/Waterway')
for i in range(14):
    hull=canal.vessel(i,0)
    p=tuple(hull[c] for c in ['x','y','z'])
    a=tuple(hull[c] for c in ['yaw','pitch','roll'])
    add(hull['hull'],p,*a,hull['s'])
    if hull['hull'] in ('FishingDory','WickerBoat'):
        p=canal.cleat(hull)
        b=V(canal.mooring(i))+V((-(1 if i%2==0 else -1)*.12,0,.61))
        d=b-V(p)
        add('Painter',p,canal.heading(p,b),math.degrees(math.asin(d.z/d.length)),0,(d.length,1,1))
    else:
        p,a=canal.mast(hull)
        add('Mast',p,*a,hull['s'])
for i,lamp in enumerate(canal.lamps(104)):add('RiverLamp',canal.float_light(lamp,0),i*67)
from passage import MOLES
x0,y0=MOLES[0]
folder='River/Passenger service'
add('PassageBoat',(x0,y0,-1.84),90,folder=folder)
add('PassageSeat',(x0,y0,-1.84+.67),90,folder=folder)
oar=json.loads((ROOT/'Content/River/Data/Punt.json').read_text())['poses'][0]
from mathutils import Matrix
def basis(triple):
    return point((-triple[1],triple[0],triple[2]))
p0=basis(oar[:3])/100+point((x0,y0,-1.84))
long=basis(oar[3:6]);up=basis(oar[6:])
sweep=add('Scull',point(p0),folder=folder)
sweep.rotation_euler=Matrix([long,up.cross(long),up]).transposed().to_euler()
r0=json.loads((ROOT/'Content/River/Data/Swallow.json').read_text())['collect'][0]
nest=V((-42.69,-11.27,6.1704))+V(r0[:3])/100
long=point(r0[3:6]);up=point(r0[6:])
held=add('Swallow',nest,folder='Paper Court/Anning')
held.rotation_euler=Matrix([long,up.cross(long),up]).transposed().to_euler()
q=math.radians(83.)
add('KiteRest',(-55.173-.962*math.cos(q),-30.843-.962*math.sin(q),5.43),83,folder='Paper Court/Anning')
for i,(x,y) in enumerate(MOLES):
    run=9.23-abs(x)-.62
    drop=1.84-.67-.02-.362
    tilt=83. if i else -math.degrees(math.atan2(drop,run))
    scale=1 if i else math.hypot(run,drop)/1.1
    add('PassageBridge',((1 if i else -1)*9.23,y,-.362),180*i,tilt,scale=(scale,1,1),folder=folder)
for i,key in enumerate(['Carriage','HandCart']):
    q=canal.cart(i,0)
    x,y=q['x'],q['y']
    add(key,(x,y,0),q['yaw'],folder='Carts')
    for side in [-1,1]:
        angle=math.radians(q['yaw']+90)
        r=side*(.85 if not i else .61)
        add('Wheel',(x+r*math.cos(angle),y+r*math.sin(angle),.55),q['yaw'],q['pitch'],folder='Carts')
for ix,light in enumerate(layout.lights):
    lamp=bpy.data.lights.new('Oil lamp','POINT')
    lamp.energy=light['lumens']*.259;lamp.shadow_soft_size=.426
    lamp.color=light.get('colour',(1.,.409 if light['temperature']>2300 else .35,.116))
    lamp.use_custom_distance=True
    lamp.cutoff_distance=light['radius']
    a=bpy.data.objects.new('Paper lights',lamp)
    collect('Illumination/Lamp pools').objects.link(a)
    a.location=point(light['p'])
sun=bpy.data.lights.new('Rain sky','SUN')
sun.energy=.981;sun.angle=.341;sun.color=(.751,.863,1)
a=bpy.data.objects.new('Cloud break',sun);collect('Illumination').objects.link(a)
a.rotation_euler=Euler((.584,-.941,.218),'XYZ')
# Overcast daylight reflected off the walls and the landings, in metres.
windows=[((-32.34,-33.25,9.14),(-32.,-33.25,.77),6,4,502),
         ((-25.7,-33.5,5.3),(-30.4,-33.25,.4),6,4,219),
         ((-50.41,-34.27,11.2),(-56.33,-33.44,6.72),5,4,445),
         ((-52.141,-33.75,7.967),(-56.57,-33.21,6.82),3,2.75,82),
         ((-24.2,17.223,7.93),(-25.063,17.12,.125),5.5,4.6,574),
         ((-25.566,14.164,2.892),(-23.86,11.87,1.132),2.21,2.7,67),
         ((-20.043,11.25,2.886),(-24.99,11.601,1.124),2.81,2.1,49)]
windows.extend([
    ((-47.494,10.614,6.094),(-47.32,14.7,1.831),3.97,2.23,231),
    ((-47.314,18.831,3.566),(-47.56,12.33,.981),2.882,2.51,132),
    ((-55.184,21.226,3.751),(-51.464,21.935,1.174),3.113,1.74,203),
    ((-54.992,26.912,2.908),(-56.921,26.84,-.491),2.62,2.161,146),
    ((-55.356,40.047,2.471),(-53.068,41.226,-.761),4.52,2.26,195)
])
for p,t,w,h,power in windows:
    soft=bpy.data.lights.new('Sky reflection','AREA')
    soft.shape='RECTANGLE';soft.energy=power;soft.size=w;soft.size_y=h;soft.color=(.685,.844,1.)
    fill=bpy.data.objects.new('Cloud light',soft)
    collect('Illumination/Open sky').objects.link(fill)
    fill.location=point(p)
    fill.rotation_euler=(point(t)-point(p)).to_track_quat('-Z','Y').to_euler()
scene.world=bpy.data.worlds.new('Grey morning')
scene.world.use_nodes=True
bg=scene.world.node_tree.nodes.get('Background')
bg.inputs['Color'].default_value=(.442,.588,.777,1)
bg.inputs['Strength'].default_value=.46
# The removable pump is separate from the static street in the animation workbench.
from feast_edit import install,N as BUCKETS
idle=install(scene,catalog,False)
assert len(idle.objects)==1+2*(3+BUCKETS)
views=[('Market bridge',(-7.9,-23.82,3.486),(2.64,-.984,2.452),24),
       ('Tea Road',(-32.7,-1.151,1.842),(-10.24,-.35,3.106),29),
       ('The crossing',(-6.704,1.381,5.663),(11.97,-.493,6.263),26),
       ('The market gate',(25.833,1.96,3.76),(57.71,-.114,8.876),29),
       ('Watchtower',(48.55,.254,13.155),(-1.72,-6.845,3.69),21),
       ('City plan',(-72.31,-99.15,77.6),(27.61,-8.09,0),27),
       ('The tea house',(-21.104,10.975,1.41),(-26.437,11.948,1.263),23),
       ('Moon garden',(-21.23,14.915,1.245),(-25.842,17.054,1.018),24),
       ('Paper Steps',(-24.63,-33.55,1.47),(-40.4,-32.93,6.14),25),
       ('Paper Court',(-51.293,-34.267,6.946),(-56.921,-32.3,6.709),34),
       ('The east window',(-39.772,-32.691,8.801),(-15.58,-34.18,5.003),23),
       ('Flying passage',(-40.026,-37.984,8.629),(-40.555,-29.688,8.227),26),
       ('Miniature',(-54.947,-34.606,6.692),(-56.227,-33.913,6.693),31),
       ('West Landing',(-4.17,-28.397,1.176),(-7.882,-31.359,-.566),27),
       ('From the tiled roofs',(-38.566,-8.342,10.581),(-8.224,-1.154,4.121),26),
       ('Caught on the ridge',(-43.925,-12.498,7.201),(-41.47,-11.168,6.661),37),
       ('The string winder',(-54.663,-33.137,6.814),(-55.72,-30.857,6.836),27),
       ('The covered passage',(-47.706,7.05,2.131),(-47.35,17.385,2.093),22),
       ('The light well',(-47.407,13.667,2.031),(-47.508,25.54,2.139),24),
       ('Stone bow',(-36.093,43.328,1.617),(-50.884,39.301,0.53),32),
       ('Dyers ward',(-26.843,53.56,14.113),(-46.692,28.299,2.766),27),
       ('The millrace',(-53.808,36.848,0.083),(-56.507,26.662,0.899),32),
       ('From the gallery',(-50.387,23.442,5.818),(-45.649,18.04,2.993),26),
       ('Consignment',(-53.022,44.515,1.439),(-50.897,41.591,-.853),22),
       ('Under the stone arch',(-47.971,41.364,-.383),(-53.17,41.529,-.491),26),
       ('Vein of the willow',(-52.921,43.319,1.006),(-53.803,43.912,.433),24),
       ('The lower landing',(-55.496,37.84,.896),(-51.903,42.437,-.708),23)]
views.extend([
    ('The Peony Shed',(35.706,-65.719,5.899),(35.766,-76.694,3.864),18),
    ('The high wire',(32.29,-67.827,7.427),(38.368,-75.324,4.963),20),
    ('The ball ground',(23.433,-52.752,1.912),(39.14,-51.781,3.124),22),
    ('Twin lights',(43.979,-61.534,2.64),(51.927,-59.133,4.623),20),
    ('Tea by the south walk',(25.073,-43.634,1.831),(26.761,-41.19,1.414),24),
    ('The Dragon Gate',(35.483,-45.927,2.398),(35.478,-41.262,2.284),26),
    ('The oil lane',(44.21,-38.151,2.361),(39.892,-31.16,2.102),29),
    ('Blue brick',(47.615,-33.408,3.17),(44.221,-24.349,6.397),20),
    ('At the turn',(45.361,-20.30,7.65),(35.50,-20.851,10.942),22),
    ('The High Watch',(20.535,-43.699,11.726),(39.317,-26.758,12.98),21),
    ('The watch desk',(39.519,-25.70,15.324),(43.161,-27.404,14.558),31),
    ('Across the roofs',(32.102,-30.204,15.418),(1.872,-.121,5.61),21),
    ('The potters fair',(99.33,35.67,3.77),(119.49,36.,6.905),23.8),
    ('Amber mask',(111.319,31.556,5.49),(117.22,33.061,6.91),34.2),
    ('A circle of horses',(116.559,35.872,12.43),(119.269,35.977,12.248),39.1),
    ('Reel and chain',(122.758,34.884,6.192),(121.789,33.07,6.08),31.),
    ('The jade spring',(112.55,37.42,1.39),(116.58,38.93,.936),33.5),
])
from dragon_rig import compose
joint_count=compose(scene,catalog,collect)
scene.frame_start=1;scene.frame_end=len(views)*48
for i,(name,p,t,lens) in enumerate(views):
    data=bpy.data.cameras.new(name)
    cam=bpy.data.objects.new(name,data);collect('Views').objects.link(cam)
    cam.location=point(p)
    cam.rotation_euler=(point(t)-point(p)).to_track_quat('-Z','Y').to_euler()
    data.lens=lens;data.clip_end=591;data.clip_start=.04
    marker=scene.timeline_markers.new(name,frame=1+i*48)
    marker.camera=cam
    if not i:scene.camera=cam
scene.view_settings.view_transform='AgX'
scene.view_settings.look='AgX - Medium High Contrast'
scene.view_settings.exposure=.371
from bian_finish import air
air(scene)
scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=16
scene.cycles.max_bounces=4;scene.cycles.diffuse_bounces=2;scene.cycles.use_denoising=True
scene.render.resolution_x=1920;scene.render.resolution_y=1080;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.unit_settings.system='METRIC'
scene.render.filepath='//Review/City'
scene.frame_set(1)
scene['reference']='Bian waterway. Timber bridges, east gate and the markets. Distances are interpretive.'
scene['source']='Blender geometry study. Animated materials, pedestrians and interaction live in the Unreal workshop.'
scene['editing']='Shared meshes. The Joinery scene contains source components. Use single user data to create local variants.'
scene['units']='Metres. The Unreal world flips the Blender Y axis.'
scene['map_seed']=11261002
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type!='VIEW_3D':continue
        space=area.spaces.active
        space.overlay.show_overlays=False
        space.clip_end=820;space.clip_start=.056
        space.shading.color_type='MATERIAL'
        space.shading.show_cavity=True;space.shading.cavity_type='BOTH';space.shading.show_shadows=True
        space.region_3d.view_perspective='CAMERA'
        space.region_3d.view_camera_zoom=9.
        space.region_3d.view_location=V((0,0,1))
        space.region_3d.view_distance=38
info=dict(linked_modules=len(catalog),objects=len(scene.objects),cameras=len(views),lights=len(layout.lights)+1+len(windows),
          library=library.name,scene=scene.name,plan=describe(layout))
print('BIAN CITY',info['objects'],len(catalog),flush=True)
expected=sum(b['dress'] for b in town.boxes)+sum(i['mesh'] not in EFFECTS for i in layout.things)
expected+=len(pendants)+joint_count+1+2*(3+BUCKETS)
expected+=1  # The dyers' free painter is articulated separately from the cloth boat.
expected+=14*2+104+5+len(MOLES)+2*3+len(layout.lights)+1+len(windows)+len(views)
assert len(scene.objects)==expected,(len(scene.objects),expected)
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'RainOnTheBian.blend'),compress=True)
(ROOT/'QA/blender_city.json').write_text(json.dumps(info,indent=1))
