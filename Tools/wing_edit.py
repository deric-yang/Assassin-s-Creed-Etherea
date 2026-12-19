"""Place the crane shots and their original keys in a separate, editable scene."""
from pathlib import Path
import hashlib,json,math,bpy
import numpy as np
from mathutils import Vector,Quaternion
ROOT=Path(__file__).resolve().parents[1]
META=ROOT/'Content/River/Data/RiverWings.json'
WAVE=ROOT/'SourceAssets/Audio/Prepared/S_RiverWings.wav'
NAME='Wings over the Bian'
VIEWS=('First light','The answer','Over the bridge','Eastward','Two banks','South finial','North finial','Cloud gate')

def keys():
    info=json.loads(META.read_text())
    f=META.with_suffix('.bin')
    assert hashlib.sha256(f.read_bytes()).hexdigest()==info['sha256']
    return info,np.fromfile(f,dtype='<f4').reshape(info['frames'],info['stride'],8)

def world(pts):return np.array(pts)*np.array([1.,-1.,1.])
def cranerot(line):return line[:,[6,3,4,5]]*[1.,-1.,1.,-1.]
def look(line):
    q=np.array([Vector(v).to_track_quat('-Z','Y') for v in world(line[:,3:6]-line[:,:3])])
    q[1:]*=np.cumprod(np.where(np.sum(q[1:]*q[:-1],axis=1)<0.,-1.,1.))[:,None]
    return q

def group(name,parent):
    sub=bpy.data.collections.new(name)
    parent.children.link(sub)
    return sub

def plot(obj,start,blocks):
    clip=bpy.data.actions.new('Keys   '+obj.name)
    for path,vals in blocks.items():
        for index,y in enumerate(np.asarray(vals).T):
            c=clip.fcurves.new(path,index=index)
            if y.max()-y.min()<2.e-7:ids=np.array([0,len(y)-1])
            else:ids=np.arange(len(y))
            c.keyframe_points.add(len(ids))
            pts=np.column_stack((start+ids,y[ids])).astype('f4')
            c.keyframe_points.foreach_set('co',pts.ravel())
            linear=bpy.types.Keyframe.bl_rna.properties['interpolation'].enum_items['LINEAR'].value
            c.keyframe_points.foreach_set('interpolation',np.full(len(ids),linear,dtype='i4'))
            c.update()
    owner=obj.animation_data_create()
    owner.action=clip
    owner.action_slot=clip.slots[0]
    return clip

def lanterns(scene,info,kit):
    # Same waterline, phases, wakes and scale formula as FRiverWings::Lights.
    sub=group('Two streams of light',scene.collection)
    def smooth(s):
        a=np.clip(s/.953,0.,1.)
        return a*a*(3.-2.*a)
    t=np.arange(info['frames'])/info['rate']
    for i,(x,y,k,phase,first) in enumerate(info['lights']):
        o=bpy.data.objects.new(f'Votive {i+1:03}',kit['RiverLamp'])
        sub.objects.link(o)
        o['ribbon_order']=i
        spin=t*.856+phase
        s=smooth(t-first)
        loc=np.column_stack((x+.04*np.sin(.764*spin),-y-.08*np.cos(.623*spin),
                            -1.829+.01872*np.cos(2.321*spin)-.16*(1.-s)))
        e=np.deg2rad(np.column_stack((2.11*np.cos(1.41*spin),-4.08*np.sin(spin),-phase*57.-t*3.56)))
        scale=np.broadcast_to(k*np.maximum(.003,s[:,None]),loc.shape)
        plot(o,1,dict(location=loc,rotation_euler=e,scale=scale))

def scene_for(city):
    s=bpy.data.scenes.new(NAME)
    s.unit_settings.system='METRIC'
    s.world=city.world.copy()
    s.world.name='Cool rain'
    bg=s.world.node_tree.nodes['Background']
    bg.inputs['Color'].default_value=(.268,.339,.503,1.)
    bg.inputs['Strength'].default_value=.249
    for child in city.collection.children:
        if child.name!='Views':s.collection.children.link(child)
    s.render.resolution_x=1920
    s.render.resolution_y=1080
    s.render.resolution_percentage=100
    s.render.filepath='//Review/Wings'
    s.render.image_settings.file_format='PNG'
    s.render.engine='CYCLES'
    s.cycles.samples=16
    s.cycles.use_denoising=True
    s.cycles.max_bounces=4
    s.cycles.diffuse_bounces=2
    s.view_settings.view_transform='AgX'
    s.view_settings.look='AgX - Medium High Contrast'
    s.view_settings.exposure=-.647
    from bian_finish import air
    air(s)
    s.world.mist_settings.depth=166.
    for n in s.node_tree.nodes:
        if n.label=='Canal mist':n.inputs[2].default_value=(.203,.239,.362,1.)
    return s

def prepare(city,guide):
    info,data=keys()
    kit={o.name[3:]:o.data for o in bpy.data.scenes['Joinery'].objects if o.type=='MESH'}
    sc=scene_for(city)
    sc.render.fps=info['rate']
    sc.frame_start=1
    sc.frame_end=info['duration']*info['rate']
    sc['motion_source']=info['sha256']
    sc['timing']='Thirty frames per second. The final key at 1141 closes the 38 second span.'
    sc['editing']='Separate world-space keys on each articulated part. These objects share meshes with Joinery.'
    nests=group('Twenty cranes',sc.collection)
    idnames=('Body','Lower neck','Upper neck','Beak','Left arm','Left wrist','Right arm','Right wrist',
             'Left shin','Left hock','Left claw','Right shin','Right hock','Right claw')
    for i in range(info['cast']):
        flock=group(f'Bird {i+1:02}',nests)
        for j,part in enumerate(info['meshes']):
            o=bpy.data.objects.new(f'{i+1:02}   '+idnames[j],kit[part])
            flock.objects.link(o)
            o.rotation_mode='QUATERNION'
            k=i*info['parts']+j
            o['flight_piece']=k
            line=data[:,k]
            plot(o,1,dict(location=world(line[:,:3])*.01,rotation_quaternion=cranerot(line),
                         scale=np.broadcast_to(line[:,7:8],(len(line),3))))
    lanterns(sc,info,kit)
    lenses=group('River cameras',sc.collection)
    guide.write('\n鹤过汴河　　8 个镜头，38 秒，每秒 30 帧\n')
    guide.write('切到同名场景，在摄影机视图从第 1 帧播放。\n')
    guide.write('领头的两只鹤为 Bird 01 与 Bird 02。每只鹤有十四组可调曲线。\n')
    guide.write('第一条音轨有配乐。此处水面船只停泊，进入游戏后会行船。\n')
    for j,tag in enumerate(VIEWS):
        ids=np.nonzero(data[:,-1,7]==j)[0]
        tic=int(ids[0])+1
        name=f'Flight {j+1}   {tag}'
        lens=bpy.data.cameras.new(name)
        lens.sensor_fit='HORIZONTAL'
        lens.sensor_width=36.
        lens.clip_start=.04
        lens.clip_end=1376.
        c=bpy.data.objects.new(name,lens)
        lenses.objects.link(c)
        c.rotation_mode='QUATERNION'
        line=data[ids,-1]
        plot(c,tic,dict(location=world(line[:,:3]),rotation_quaternion=look(line)))
        plot(lens,tic,dict(lens=(18./np.tan(np.deg2rad(line[:,6]/2.)))[:,None]))
        sc.timeline_markers.new(tag,frame=tic).camera=c
        guide.write(f' {tic:4}   {name}\n')
        if j==0:sc.camera=c
    seq=sc.sequence_editor_create()
    track=seq.strips.new_sound('The four landings',str(WAVE),channel=1,frame_start=1)
    track.volume=.65
    sc['music_sha256']=hashlib.sha256(WAVE.read_bytes()).hexdigest()
    sound=track.sound
    assert sound
    sc.frame_set(1)
    return sound

def verify():
    info,data=keys()
    sc=bpy.data.scenes[NAME]
    old=bpy.context.window.scene
    bpy.context.window.scene=sc
    assert len(sc.timeline_markers)==8
    assert sc.frame_end==1140 and sc.render.fps==30
    audio=sc.sequence_editor.strips[0].sound
    assert audio.packed_file and hashlib.sha256(audio.packed_file.data).hexdigest()==sc['music_sha256']
    rigs={o['flight_piece']:o for o in sc.objects if 'flight_piece' in o}
    lamps={o['ribbon_order']:o for o in sc.objects if 'ribbon_order' in o}
    assert len(rigs)==280 and len(lamps)==108 and sc['motion_source']==info['sha256']
    bad=0.
    positions=0
    frames=[1,39,121,141,142,166,264,265,302,402,403,462,555,556,594,678,679,749,
            791,804,805,833,880,912,913,977,1112,1140]
    angle=0.
    for f in frames:
        sc.frame_set(f)
        cs=data[f-1,-1]
        assert sc.camera.name.startswith(f'Flight {int(cs[-1])+1} '),(f,sc.camera.name)
        graph=bpy.context.evaluated_depsgraph_get()
        camera=sc.camera.evaluated_get(graph)
        axis=camera.rotation_quaternion@Vector((0.,0.,-1.))
        target=Vector(world(cs[3:6]-cs[:3])).normalized()
        angle=max(angle,abs(math.degrees(camera.data.angle_x)-cs[6]),(axis-target).length)
        assert (camera.location-Vector(world(cs[:3]))).length<.0001
        for j,src in rigs.items():
            o=src.evaluated_get(graph)
            line=data[f-1,j]
            expected=Vector(world(line[:3])*.01)
            quat=Quaternion((line[6],-line[3],line[4],-line[5]))
            delta=max((o.location-expected).length,1.-abs(o.rotation_quaternion.dot(quat)),abs(o.scale.x-line[7]))
            if delta>.0001:raise ValueError((f,j,delta))
            bad=max(bad,delta)
            positions+=1
    assert angle<.00016,angle
    assert all(o.evaluated_get(graph).scale.x>.4 for o in lamps.values())
    sc.frame_set(1)
    bpy.context.window.scene=old
    return dict(scene=NAME,checks=positions,objects=len(rigs),votives=len(lamps),frames=sc.frame_end,cameras=8,
        maxLocationRotationScale=float(bad),maxLensOrDirectionDelta=float(angle),score=sc['music_sha256'],
        transforms=info['sha256'],wave=audio.filepath)
