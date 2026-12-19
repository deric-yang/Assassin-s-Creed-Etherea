"""Bundle the original courier with switchable passes of the portable study reel."""
from pathlib import Path
from math import pi,radians,sin,cos,atan2
from mathutils import Vector as V,Matrix as M
import bpy,json,sys,hashlib,numpy as np
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
from bian_courier import rain_hat
ROOT=here.parent
folder=ROOT/'SourceAssets/Characters/FerryRunner/Mantle'
OUT=ROOT/'Distribution/Workshop'
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
sc=bpy.context.scene;sc.name='Dispatch at the ferry'
sc.render.fps=30
bpy.ops.import_scene.gltf(filepath=str(folder/'Tailor.glb'),bone_heuristic='BLENDER')
for obj in bpy.data.objects:
    if obj.type=='MESH' and obj.name=='Icosphere':
        obj.hide_render=True
        obj.hide_set(True)
arm=bpy.data.objects['Armature']
case=bpy.data.objects['DispatchCase']
coat=bpy.data.objects['NightPost']
actor=bpy.data.objects['FerryRunner']
arm.data.display_type='STICK'
arm.show_in_front=False
arm.name='Courier'
arm.data.name='River post • 23 joints'
kit=rain_hat()
hat=kit.build()
hat.name='Split bamboo and lacquer'
hat.vertex_groups.clear()
hat.vertex_groups.new(name='Head').add(list(range(len(kit.v))),1.,'REPLACE')
# Blender imports the character looking along -Y. Change only the object's
# data, before applying the Armature modifier, so every binding is identity.
rot=(M.Rotation(-pi/2,4,'Z')@M.Translation(V((-.029,0,1.678)))@
    M.Rotation(radians(-4.2),4,'Y')@M.Rotation(radians(.76),4,'X')@
    M.Diagonal(V((.678,.678,.938,1.))))
hat.data.transform(rot)
hat.parent=arm
hat.modifiers.new('Bamboo binding','ARMATURE').object=arm
def gather(title,pieces):
    c=bpy.data.collections.new(title)
    sc.collection.children.link(c)
    for ob in pieces:
        for current in list(ob.users_collection):current.objects.unlink(ob)
        c.objects.link(ob)
    return c
gather('01   Courier and clothing',[arm,actor,coat,hat,case])
# All 25 clips are independent sources. Keep the rig accessible and arrange
# them sequentially on a single strip track in this inspection file.
acts=['Rest','Walk','Jog','Run','Land','Climb','Float','Tuck','Sail','Gaze','Dive',
      'Kneel','Lower','Offer','Reverence','Seat','Sit','Stand','Taste','Gather',
      'Pass','DrawCord','Drive','Guard','Lift']
for a in acts:assert a in bpy.data.actions,a
anim=arm.animation_data
anim.action=None
for t in list(anim.nla_tracks):anim.nla_tracks.remove(t)
for bone in arm.pose.bones:bone.matrix_basis=M.Identity(4)
track=anim.nla_tracks.new();track.name='River motion index'
index={};first=1
for a in acts:
    act=bpy.data.actions[a]
    act.use_fake_user=True
    strip=track.strips.new(a,first,act)
    strip.name=a
    strip.extrapolation='NOTHING'
    strip.blend_type='REPLACE'
    stop=int(round(strip.frame_end))
    index[a]=[first,stop]
    sc.timeline_markers.new(a,frame=first)
    first=stop+1
# Mirroring the two hand-overs, stow after the first sweep of Gather and
# restore after the arms clear the back on Pass. Kite remains a level prop.
for visible,frame in [(True,1),(False,index['Gather'][0]+38),(True,index['Pass'][0]+21)]:
    for key in ('hide_viewport','hide_render'):
        setattr(case,key,not visible)
        case.keyframe_insert(key,frame=frame)
sc.frame_start=1;sc.frame_end=first-1
sc.frame_set(1)
def material(name,albedo,metal=.0,rough=.53):
    mat=bpy.data.materials.new(name)
    mat.use_nodes=True
    n=mat.node_tree.nodes.get('Principled BSDF')
    mat.diffuse_color=(*albedo,1.)
    for key,v in {'Base Color':mat.diffuse_color,'Metallic':metal,'Roughness':rough}.items():
        n.inputs[key].default_value=v
    return mat

def clothwork():
    atlas={}
    for k in ['Jacquard','Dew']:
        t=bpy.data.images.load(str(folder/('T_Post'+k+'.png')))
        t.colorspace_settings.name='Non-Color'
        t.pack()
        atlas[k]=t
    for name in sorted({m.name for m in coat.data.materials}|{m.name for m in case.data.materials}):
        mat=bpy.data.materials[name]
        nodes=mat.node_tree.nodes
        p=next(node for node in nodes if node.type=='BSDF_PRINCIPLED')
        def node(key,x,y):
            v=nodes.new('ShaderNode'+key);v.location=(x,y)
            return v
        def link(a,b):mat.node_tree.links.new(a,b)
        uv=node('TexCoord',-1250,-260)
        scale=node('VectorMath',-1030,-260);scale.operation='SCALE'
        scale.inputs['Scale'].default_value=2.14
        link(uv.outputs['UV'],scale.inputs[0])
        fabric=name.endswith(('Silk','Winter','SealCord','Plum'))
        tiles=[]
        for j,k in enumerate(atlas):
            tex=node('TexImage',-825,235-j*417);tex.image=atlas[k];tex.label=k
            link(scale.outputs[0],tex.inputs[0])
            mask=node('SeparateColor',-526,168-j*399)
            link(tex.outputs['Color'],mask.inputs[0])
            tiles.append(mask)
        m=node('MixRGB',-299,216)
        m.blend_type='MULTIPLY';m.inputs[0].default_value=.77
        colour=tuple(float(x) for x in p.inputs['Base Color'].default_value)
        m.inputs[1].default_value=tuple(1.35*x for x in colour[:3])+(1.,)
        link(tiles[0].outputs[0 if fabric else 1],m.inputs[2])
        dec=node('MixRGB',-100,206)
        dec.blend_type='MIX'
        dec.inputs[2].default_value=tuple(1.17*x for x in colour[:3])+(1.,)
        link(m.outputs[0],dec.inputs[1])
        link(tiles[0].outputs[2],dec.inputs[0])
        link(dec.outputs[0] if fabric else m.outputs[0],p.inputs['Base Color'])
        relief=node('Bump',-260,-271)
        relief.inputs['Strength'].default_value=.36
        relief.inputs['Distance'].default_value=.00066
        link(tiles[0].outputs[0 if fabric else 1],relief.inputs['Height'])
        dew=node('Bump',-26,-258)
        dew.inputs['Strength'].default_value=.401
        dew.inputs['Distance'].default_value=.00182
        link(relief.outputs['Normal'],dew.inputs['Normal'])
        link(tiles[1].outputs[2],dew.inputs['Height'])
        link(dew.outputs[0],p.inputs['Normal'])
        rough=node('Math',-270,-66)
        rough.operation='MULTIPLY_ADD'
        rough.inputs[1].default_value=-.147
        rough.inputs[2].default_value=p.inputs['Roughness'].default_value-.108*(1 if fabric else .09)
        link(tiles[1].outputs[2],rough.inputs[0]);link(rough.outputs[0],p.inputs['Roughness'])
        p.location=(204,32)
        for obj in nodes:
            if obj.type=='OUTPUT_MATERIAL':obj.location=(546,74)
    for m in hat.data.materials:
        p=m.node_tree.nodes.get('Principled BSDF')
        p.inputs['Roughness'].default_value=.428
        if m.name in ('Mat_ReedOil','Mat_Sedge'):
            ink=p.inputs['Base Color'].default_value
            p.inputs['Base Color'].default_value=tuple(.269*v for v in ink[:3])+(1.,)
        if m.name=='Mat_Brass':p.inputs['Metallic'].default_value=.629
clothwork()

props=[]
def pedestal(r,z,depth,mat,title):
    bpy.ops.mesh.primitive_cylinder_add(vertices=144,radius=r,depth=depth,location=(0.,0.,z-depth*.5))
    ob=bpy.context.object;ob.data.materials.append(mat)
    ob.name=title
    edge=ob.modifiers.new('Hand bevel','BEVEL')
    edge.width=min(.012,depth*.209);edge.segments=4
    ob.modifiers.new('Crisp edge','WEIGHTED_NORMAL')
    props.append(ob)
black=material('Lacquered ash',(.021,.025,.023),.243,.293)
brass=material('Brushed bronze',(.33,.21,.094),.63,.38)
pedestal(.806,-.003,.053,black,'Inked platform')
pedestal(.809,-.056,.007,brass,'Inset ribbon')
pedestal(.803,-.063,.063,black,'Shadow line')
for n in [.67,.684,.757]:
    bpy.ops.mesh.primitive_torus_add(major_radius=n,minor_radius=.00172,major_segments=144,minor_segments=6,location=(0.,0.,-.0032))
    ob=bpy.context.object;ob.name='Engraved ring';ob.data.materials.append(brass)
    props.append(ob)
pedestal(125.,-.126,1.44,material('Stone',(.018,.028,.027),.023,.568),'Stage floor')
# A single turned cyclorama catches the far edge of all six lenses.
cc=material('Blue paper',(.021,.031,.033),0.,.74)
paper=cc.node_tree.nodes.get('Principled BSDF')
paper.inputs['Emission Color'].default_value=(.0082,.0164,.0196,1.)
paper.inputs['Emission Strength'].default_value=.804
rings=[(.012,-.125),(5.931,-.125)]
for i in range(1,25):
    a=pi/2.*i/24.
    rings.append((5.931+3.172*sin(a),-.125+3.172*(1.-cos(a))))
rings.append((rings[-1][0],14.47))
n=144
points=[(r*cos(i*2*pi/n),r*sin(i*2*pi/n),z) for r,z in rings for i in range(n)]
panels=[]
for k in range(len(rings)-1):
    for i in range(n):
        a=k*n+i;b=k*n+(i+1)%n
        panels.append((a,a+n,b+n,b))
back=bpy.data.meshes.new('Cove')
back.from_pydata(points,[],panels)
for poly in back.polygons:poly.use_smooth=True
back.materials.append(cc)
props.append(bpy.data.objects.new('Paper sweep',back))
gather('02   Lacquer stage',props)
def place(obj,where,at):
    obj.location=where
    obj.rotation_euler=(V(at)-V(where)).to_track_quat('-Z','Y').to_euler()
    sc.collection.objects.link(obj)
    return obj
lights=[]
def lamp(title,where,at,power,rgb,d,sy):
    l=bpy.data.lights.new(title,'AREA');l.energy=power;l.color=rgb;l.shape='RECTANGLE';l.size=d;l.size_y=sy
    lights.append(place(bpy.data.objects.new(title,l),where,at))
lamp('Dawn',(-2.25,1.47,3.23),(0,0,1.14),223,(.77,.872,1.),2.1,2.7)
lamp('Last lantern',(1.28,-.81,2.53),(0,0,1.14),166,(1.,.584,.323),.63,1.762)
lamp('Glancing blue',(-.35,-1.49,2.69),(0,0,1.277),146,(.682,.85,1.),1.13,1.2)
lamp('Paper bounce',(1.95,2.34,1.05),(0,0,.723),103,(.855,.924,1.),1.34,2.42)
lamp('Reflected daylight',(.46,-2.1,1.013),(0.,-.1,1.61),26,(.72,.872,.939),.87,.59)
lamp('Canopy',(.16,.37,3.04),(0,0,0),61,(.72,.9,1.),1.26,1.31)
gather('03   Light rig',lights)
cameras=[]
def lens(title,xyz,z,mm,shift=0.):
    data=bpy.data.cameras.new(title)
    data.lens=mm;data.sensor_fit='VERTICAL';data.sensor_height=24.
    data.shift_x=shift
    ob=place(bpy.data.objects.new(title,data),xyz,(0,.038,z))
    cameras.append(ob)
lens('Back',(-2.23,5.279,1.992),.914,58)
lens('Front',(2.06,-5.385,1.411),.91,58)
lens('Case',(1.664,3.33,1.72),1.366,80,.029)
lens('Left',(-5.881,.621,1.113),.919,62)
lens('Leap',(-2.692,5.126,1.781),1.03,58)
lens('Stitch',(-1.115,1.946,1.48),1.345,89)
gather('04   Lenses',cameras)
sc.camera=cameras[0]
sc.world=bpy.data.worlds.new('Blue hour')
sc.world.use_nodes=True
bg=sc.world.node_tree.nodes.get('Background')
bg.inputs[0].default_value=(.126,.197,.233,1.)
bg.inputs[1].default_value=.372
sc.render.engine='CYCLES'
sc.cycles.samples=40
sc.cycles.use_denoising=True
sc.cycles.max_bounces=5
sc.cycles.device='CPU'
sc.render.resolution_x=1200;sc.render.resolution_y=1440;sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG'
sc.view_settings.view_transform='AgX'
sc.view_settings.look='AgX - Medium High Contrast'
sc.render.filepath='//StudyFrames/Courier_'
sc.frame_set(22)
bpy.ops.object.select_all(action='DESELECT')
bpy.context.view_layer.objects.active=arm
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type!='VIEW_3D':continue
        sp=area.spaces.active
        sp.overlay.show_overlays=False
        sp.shading.color_type='MATERIAL'
        sp.shading.show_cavity=True
        sp.shading.cavity_type='WORLD'
        sp.region_3d.view_perspective='CAMERA'
        sp.region_3d.view_camera_zoom=9
        sp.region_3d.view_location=(0,0,1)
        sp.region_3d.view_distance=3.85
        sp.clip_start=.013
readme=bpy.data.texts.new('Start here')
readme.write("""RAIN ON THE BIAN     /     NIGHT POST

Editable studio study, in metres at 30 fps. Use the timeline markers or
the NLA Editor to review each separate in-place motion. Each source clip
plays once. Hard cuts and no world travel are intentional in this file.

Render with F12. The six cameras are in the Lenses collection. The case
is hidden for the hand-over, as in the playable build. The swallow, ropes,
cup and other contact props belong to the world. They are omitted here.
Studio light and Blender shading are approximations. Rendered engine
evidence is kept separate. No screenshot of another game is embedded.

Original Tripo courier and rig prepared for this project. The fitted
outfit, dispatch tube, hat and studio are original Blender geometry.
Motion includes adapted CC0 clips from Quaternius Universal Animation
Library 1 and 2 and hand-authored work. See the embedded notices.

""")
for a,(lo,hi) in index.items():readme.write(f'{lo:4d}   {hi:4d}     {a}\n')
for n in [1,2]:
    credit=ROOT/f'SourceAssets/Quaternius/UAL{n}/License.txt'
    bpy.data.texts.new('Quaternius '+str(n)).write(credit.read_text(encoding='utf-8-sig'))
bpy.ops.file.pack_all()
out=OUT/'NightPost.blend'
OUT.mkdir(exist_ok=True,parents=True)
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=False)
report=dict(frames=index,end=sc.frame_end,rate=30,bones=len(arm.data.bones),
            cameras=[o.name for o in cameras],sha256=hashlib.sha256(out.read_bytes()).hexdigest())
print('COURIER',out,sc.frame_end,'frames',len(index),'clips')
out.with_suffix('.json').write_text(json.dumps(report,indent=2))
