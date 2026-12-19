"""Lantern Mountain. The same six releases on each side as the game.
Everything uses ordinary Blender animation data. No script drivers at playback.
"""
from pathlib import Path
from math import pi,tau,cos,sin,atan2,log,radians
import math
import bpy,bmesh,numpy as np,sys,json,re,hashlib
from mathutils import Vector as V
sys.path.insert(0,str(Path(__file__).resolve().parent))
from wing_edit import plot,group
from mountain_score import FLIGHT,DURATION,taps,open_at
import mountain as m
ROOT=Path(__file__).resolve().parents[1]
MUSIC=ROOT/'SourceAssets/Audio/Prepared'
NAME='Lantern Mountain'
DRY='Idle pump'
FPS=30
COUNT=round(FPS*DURATION)
N=24
L=m.DELIVERY_Z-m.RETURN_Z
ARC=pi*m.ROLL_R
LENGTH=2.*L+2.*ARC
RATE=5.6
def xyz(p):return V((p[0],-p[1],p[2]))
def case(s,t,slot):
    turns=t/ RATE + (.125 if s>0 else 0.)
    distance=turns*tau*m.ROLL_R+LENGTH*slot/N
    x=m.ROLL_X
    q=distance%LENGTH
    a=np.maximum(0.,np.minimum(pi,(q-L)/m.ROLL_R))+np.maximum(0.,(q-(2*L+ARC))/m.ROLL_R)
    z=m.RETURN_Z+np.clip(q,0.,L)-np.clip(q-L-ARC,0.,L)
    y=m.Y+s*2.986+m.ROLL_R*np.cos(a)
    z+=m.ROLL_R*np.sin(a)
    return np.column_stack((x+q*0,-y,z)),a+np.floor(distance/LENGTH)*tau
def install(sc,kit,live):
    col=group('The moving works' if live else DRY,sc.collection)
    def copy(k,label,p):
        obj=bpy.data.objects.new(('Moving ' if live else '')+label,kit[k].data)
        col.objects.link(obj)
        obj.location=xyz(p)
        return obj
    def attach(obj,p=None,roll=None,spin=None):
        blocks={}
        if p is not None:blocks['location']=p
        a=t*0
        if roll is not None:blocks['rotation_euler']=np.column_stack((-roll,a,a))
        if spin is not None:blocks['rotation_euler']=np.column_stack((a,a,-spin))
        if live:plot(obj,1,blocks)
        else:
            for k,v in blocks.items():setattr(obj,k,v[0])
    t=np.arange(COUNT)/FPS
    band=copy('FeastRoundel','The six horses',m.MAST)
    attach(band,spin=t*tau*.1211)
    for i,name in enumerate(['Amber','Jade']):
        s=2*i-1
        rig=m.WHEELS[i]
        spin=tau*(t/RATE+(.125 if i else 0.))
        hand=copy('FeastReel',name+' reel',rig)
        attach(hand,roll=spin)
        for z,tag in [(m.RETURN_Z,' return'),(m.DELIVERY_Z,' header')]:
            reel=copy('FeastRoll',name+tag,(m.ROLL_X,rig[1],z))
            attach(reel,roll=spin)
        for j in range(N):
            p,a=case(s,t,j)
            cup=copy('FeastBucket',f'{name} bucket {j+1:02}',(0,0,0))
            attach(cup,p,roll=a)
    return col

def foam(col,kit,s,tag):
    # UV0.X is the actual flight time to this fragment of the sheet. Delay
    # the release mask by that amount. No cuts in the cascade at the valve.
    sheet=kit['FeastFlow'].data.copy()
    bm=bmesh.new();bm.from_mesh(sheet)
    slot=next(i for i,k in enumerate(sheet.materials) if k.name=='Mat_Cascade')
    discard=[f for f in bm.faces if f.material_index!=slot or f.calc_center_median().y*s>0.]
    bmesh.ops.delete(bm,geom=discard,context='FACES')
    bm.to_mesh(sheet);bm.free()
    sheet.materials.clear()
    assert len(sheet.polygons)>600
    jet=bpy.data.objects.new(tag+' cascade',sheet)
    col.objects.link(jet)
    jet.location=xyz((m.SUMP,m.Y,0))
    mat=bpy.data.materials.new(tag+' water')
    mat.use_nodes=True
    shade=mat.node_tree; nodes=shade.nodes; nodes.clear()
    def node(kind,x,y,name):
        a=nodes.new('ShaderNode'+kind);a.name=name;a.label=name;a.location=(x,y);return a
    def link(a,b,slot):
        if isinstance(a,(float,int)):b.inputs[slot].default_value=a
        else:shade.links.new(a,b.inputs[slot])
    def mix(op,a,b,x,y):
        c=node('Math',x,y,op.capitalize())
        c.operation=op;link(a,c,0);link(b,c,1)
        c.hide=True
        return c.outputs[0]
    u=node('TexCoord',-1010,-20,'Cascade time')
    uv=node('SeparateXYZ',-816,-20,'Seconds of fall')
    link(u.outputs['UV'],uv,0)
    t=node('Value',-832,96,'Time in seconds')
    for f in [1,COUNT]:
        t.outputs[0].default_value=(f-1)/FPS
        t.outputs[0].keyframe_insert(data_path='default_value',frame=f)
    for fc in shade.animation_data.action.fcurves:
        for k in fc.keyframe_points:k.interpolation='LINEAR'
    age=mix('SUBTRACT',t.outputs[0],uv.outputs[0],-610,30)
    mask=None
    for j,(a,b) in enumerate(taps(s)):
        y=230-j*149
        v=mix('GREATER_THAN',age,a+.032,-417,y)
        w=mix('LESS_THAN',age,b-.048,-417,y-52)
        gate=mix('MULTIPLY',v,w,-236,y)
        mask=gate if j==0 else mix('MAXIMUM',mask,gate,-61,y+49)
    mix0=node('MixShader',472,50,'Gated current')
    off=node('BsdfTransparent',232,35,'Air')
    on=node('BsdfPrincipled',215,-80,'Foaming water')
    on.inputs['Base Color'].default_value=(.273,.462,.561,1.)
    on.inputs['Metallic'].default_value=.42
    on.inputs['Roughness'].default_value=.21
    on.inputs['Emission Color'].default_value=(.66,.397,.27,1.) if s<0 else (.28,.65,.681,1.)
    on.inputs['Emission Strength'].default_value=.193
    link(mask,mix0,0);link(off.outputs[0],mix0,1);link(on.outputs[0],mix0,2)
    link(mix0.outputs[0],node('OutputMaterial',666,50,'Pour'),0)
    sheet.materials.append(mat)
    for p in sheet.polygons:p.material_index=0
    jet['curve_source']='Tools/mountain_score.py'
    jet['release_count']=len(taps(s))
    jet['free_fall_seconds']=FLIGHT
    # Viewport visibility gets its own opening keys. Precision downstream
    # timing belongs to the shader. Empty frames skip transparent ray work.
    for j in ['hide_render','hide_viewport']:
        setattr(jet,j,True);jet.keyframe_insert(data_path=j,frame=1)
        for a,b in taps(s):
            for at,off in [(a,False),(b+FLIGHT,True)]:
                if off and any(c<b+FLIGHT<d+FLIGHT for c,d in taps(s)):continue
                setattr(jet,j,off);jet.keyframe_insert(data_path=j,frame=int(at*FPS)+1)
    rng=np.random.default_rng(1888+s)
    mesh=bpy.data.meshes.new(tag+' splash')
    bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=1,radius=1.)
    bm.to_mesh(mesh);bm.free()
    mesh.materials.append(bpy.data.materials['Mat_FrostSilk'])
    t=np.arange(COUNT)/FPS
    for j in range(18):
        o=bpy.data.objects.new(f'{tag} drop {j+1:02d}',mesh)
        col.objects.link(o)
        a=j*2.39996
        life=rng.uniform(.235,.514)
        u=(t+life*rng.random())%life
        r=.112+u*rng.uniform(.47,1.02)
        x=116.11+np.cos(a)*r
        y=36.+s*2.938+np.sin(a)*r
        z=.622+4.905*u*(life-u)
        fade=np.sin(pi*u/life)*np.array([open_at(s,f-FLIGHT-g) for f,g in zip(t,u)])
        q=fade*rng.uniform(.007,.017)
        plot(o,1,{'location':np.column_stack([x,-y,z]),'scale':np.column_stack([q,q,q*(1.4+3*np.abs(2*u/life-1))])})
    return jet

ARTISANS=['Woodworker','SilkDyer']
def worker(sc,col,index):
    name=ARTISANS[index]
    path=ROOT/'SourceAssets/Characters'/name/'Prepared/Windlass01'/(name+'.glb')
    doc=json.loads(path.with_name('motion.json').read_text())
    assert doc['sha256']==hashlib.sha256(path.read_bytes()).hexdigest()
    sc[name+'GLB']=doc['sha256']
    previous=set(bpy.data.objects)
    before=set(bpy.data.actions)
    bpy.ops.import_scene.gltf(filepath=str(path),bone_heuristic='BLENDER')
    # Keep glTF joint display geometry in its original hidden collection.
    incoming=[o for o in bpy.data.objects if o not in previous]
    helpers={b.custom_shape for o in incoming if o.type=='ARMATURE' for b in o.pose.bones if b.custom_shape}
    for helper in helpers:helper.hide_render=True
    objects=[o for o in incoming if o not in helpers and not (o.users_collection and all(c.hide_render for c in o.users_collection))]
    assert len([o for o in objects if o.type=='MESH'])==1,[(o.name,o.type) for o in objects]
    for obj in objects:
        for c in list(obj.users_collection):c.objects.unlink(obj)
        col.objects.link(obj)
    rig=next(o for o in objects if o.type=='ARMATURE')
    assert len(rig.pose.bones)==23
    motion=next(a for a in bpy.data.actions if a not in before and a.name.startswith('Windlass'))
    motion.name=name+'    |    Quarter turn'
    rig.name=['Amber wheel keeper','Jade wheel keeper'][index]
    sc[name]=rig.name
    machine=bpy.data.objects.new(name+' mark',None)
    machine.empty_display_type='ARROWS';machine.empty_display_size=.27
    machine.location=xyz((122.297,m.WHEELS[index][1],4.929))
    machine.rotation_euler[2]=-pi*.5
    col.objects.link(machine)
    for obj in objects:
        if not obj.parent:obj.parent=machine
    anim=rig.animation_data_create()
    anim.action=None
    for track in list(anim.nla_tracks):anim.nla_tracks.remove(track)
    track=anim.nla_tracks.new();track.name=name+'    |    Winding'
    start=1-index*21
    n=track.strips.new('Take the load',start,motion)
    n.scale=42./(motion.frame_range[1]-motion.frame_range[0])
    n.repeat=25
    n.extrapolation='NOTHING'
    n.use_auto_blend=False
    return rig

def camera_table():
    body=(ROOT/'Source/Bianjing/RiverMountain.cpp').read_text(encoding='utf8').split('static const FShot Cuts[Angles]={')[1].split('};')[0]
    # The review views share the actual shot definitions with the game.
    rows=[[float(k) for k in re.findall(r'-?(?:\d+(?:\.\d*)?|\.\d+)',line)] for line in body.splitlines() if line.strip().startswith('{')]
    assert len(rows)==17 and all(len(row)==15 for row in rows)
    return rows

def lens(t,rows):
    k=max(i for i,row in enumerate(rows) if t+1.e-8>=row[0])
    r=rows[k]
    end=rows[k+1][0] if k+1<len(rows) else DURATION
    f=(t-r[0])/(end-r[0])
    u=f*.587+f*f*(3-2*f)*.413
    return k,xyz(r[1:4]).lerp(xyz(r[4:7]),u),xyz(r[7:10]).lerp(xyz(r[10:13]),u),r[13]+(r[14]-r[13])*u

def cameras(sc):
    names=['Potters row','Jade winch','Six horses','First breath','The amber pool','Jade mask',
           'Silk lotus','Amber winch','Challenge','Alternating springs','The crown',
           'Double fall','Over the eaves','At the well','Ember','Sea foam','Parting']
    views=group('A procession in seventeen views',sc.collection)
    rows=camera_table()
    for i in range(COUNT):
        k,p,q,fov=lens(i/FPS,rows)
        if not i or k!=last:
            data=bpy.data.cameras.new(names[k]);data.clip_start=.032;data.clip_end=527.
            cam=bpy.data.objects.new(f'{k+1:02d}   {names[k]}',data)
            cam.rotation_mode='QUATERNION'
            views.objects.link(cam)
            mark=sc.timeline_markers.new(names[k],frame=1+i);mark.camera=cam
            if not i:sc.camera=cam
            last=k
        cam.location=p
        rot=(q-p).to_track_quat('-Z','Y')
        if cam.rotation_quaternion.dot(rot)<0.:rot.negate()
        cam.rotation_quaternion=rot
        cam.keyframe_insert('location',frame=i+1)
        cam.keyframe_insert('rotation_quaternion',frame=i+1)
        data.lens=18./math.tan(math.radians(fov*.5))
        data.keyframe_insert('lens',frame=i+1)
    for label in ['Amber','Jade']:
        i=int(label=='Jade')
        for j,(a,b) in enumerate(taps(2*i-1)):
            sc[label+' release '+str(j+1)]=a
            sc[label+' impact '+str(j+1)]=a+FLIGHT

def lighting(sc,col):
    ticks=np.arange(COUNT)/FPS
    for i,label in enumerate(['Amber','Jade']):
        s=2*i-1
        for j,(a,p,b) in enumerate([(0.,(115.73,36+s*2.68,6.13),92.),(FLIGHT,(116.06,36+s*2.94,1.02),51.),
                                 (0.,(122.26,36+s*3.12,6.75),27.)]):
            data=bpy.data.lights.new(label+' light '+str(j+1),'POINT')
            data.color=(1.,.513,.217) if j==2 else ((.226,.931,.86) if i else (1.,.24,.087))
            data.shadow_soft_size=.264
            o=bpy.data.objects.new(data.name,data);col.objects.link(o);o.location=xyz(p)
            data.energy=b
            if j==2:continue
            for f,t in enumerate(ticks):
                duration=open_at(s,t-a)
                data.energy=b*(.105+.87*duration)
                data.keyframe_insert('energy',frame=f+1)

def prepare(city,guide):
    from bian_finish import air
    sc=bpy.data.scenes.new(NAME)
    sc.unit_settings.system='METRIC'
    sc.world=city.world.copy();sc.world.name='Spring dusk'
    for child in city.collection.children:
        if child.name not in ('Views',DRY):sc.collection.children.link(child)
    sc.render.resolution_x=1920;sc.render.resolution_y=1080
    sc.render.resolution_percentage=100;sc.render.filepath='//Review/Mountain'
    sc.render.image_settings.file_format='PNG'
    sc.render.engine='CYCLES'
    sc.cycles.samples=16;sc.cycles.use_denoising=True;sc.cycles.max_bounces=5
    sc.cycles.transparent_max_bounces=15
    sc.view_settings.view_transform='AgX'
    sc.view_settings.look='AgX - Medium High Contrast'
    sc.view_settings.exposure=.063
    sc.render.fps=FPS;sc.frame_start=1;sc.frame_end=COUNT
    air(sc)
    original=bpy.context.window.scene;bpy.context.window.scene=sc
    kit={o.name[3:]:o for o in bpy.data.scenes['Joinery'].objects if o.type=='MESH'}
    install(sc,kit,True)
    actors=group('Keepers of the wheels',sc.collection)
    spray=group('The two springs',sc.collection)
    for i,tag in enumerate(['Amber','Jade']):
        worker(sc,actors,i)
        foam(spray,kit,2*i-1,tag)
    cameras(sc)
    lighting(sc,spray)
    seq=sc.sequence_editor_create();sounds=[]
    for i,key in enumerate(['FestivalWind','CopperFall','JadeFall']):
        file=MUSIC/('S_'+key+'.wav')
        cue=seq.strips.new_sound(key,str(file),channel=i+1,frame_start=1)
        cue.volume=.72 if i==0 else .296
        sc[key]=hashlib.sha256(file.read_bytes()).hexdigest()
        sounds.append(cue.sound)
    guide.write('\n灯山夜宴　　17 个镜头，33.6 秒，每秒 30 帧\n')
    guide.write('在 The moving works 中查看两组传动与四十八只灯盏。绞盘手每 42 帧转四分之一圈，可在非线性动画轨道上检查。\n')
    guide.write('选取任一道水瀑。横向纹理坐标按水滴的飞行时间延迟放水。按 F12 渲染，可看水流前缘与逐盏溅起的水花。\n')
    guide.write('三条音轨分别为原创配乐和两道水声。此处庭院静置，天气与人群在游戏中演算。\n')
    guide.write('人物与绑定来自项目台账中的 Tripo 原创角色。绞盘动作、机关、节奏与音效由项目制作。\n')
    sc.frame_set(1);bpy.context.window.scene=original
    return sounds

def verify():
    sc=bpy.data.scenes[NAME]
    saved=bpy.context.window.scene;bpy.context.window.scene=sc
    assert len(sc.timeline_markers)==17 and sc.frame_end==COUNT
    assert not any(o.type=='MESH' and not o.hide_render and o.name.startswith('Icosphere') and any(c.name=='Keepers of the wheels' for c in o.users_collection) for o in sc.objects)
    truth=np.load(ROOT/'QA/FeastTruth.npz')
    count=0;err=0.;bucket=0.;cam=0.
    samples=list(range(1,127,7))+[169,211,253,295,337,379,421,463,505,547,589,631,673,715,757,799,841,883,925,967]
    markers=camera_table()
    for f in samples:
        sc.frame_set(f)
        g=bpy.context.evaluated_depsgraph_get()
        c=sc.camera.evaluated_get(g)
        _,eye,at,fov=lens((f-1)/FPS,markers)
        cam=max(cam,float((c.matrix_world.translation-eye).length))
        assert abs(c.data.lens-18./math.tan(radians(fov*.5)))<.002
        assert (c.matrix_world.to_quaternion()@V((0,0,-1))-(at-eye).normalized()).length<.0002
        for i,name in enumerate(ARTISANS):
            rig=sc.objects[sc[name]].evaluated_get(g)
            obs=np.array([tuple(rig.matrix_world@rig.pose.bones[str(k)].head) for k in truth[name+'Joints']])
            exact=truth[name][round(((f-1+i*21)%42)*60/42)]
            worst=np.linalg.norm(obs-exact,axis=1)*100.
            count+=len(worst)
            if worst.max()>.024 and f==1:print('Pose check',name,worst.max(),truth[name+'Joints'][worst.argmax()],obs[worst.argmax()],exact[worst.argmax()],flush=True)
            err=max(err,float(worst.max()))
            side='Jade' if i else 'Amber'
            for j in range(N):
                p,_=case(2*i-1,np.array([(f-1)/FPS]),j)
                o=sc.objects[f'Moving {side} bucket {j+1:02}'].evaluated_get(g)
                bucket=max(bucket,float((o.matrix_world.translation-V(p[0])).length)*100.)
    print('Pump check',count,err,bucket,cam,flush=True)
    assert err<.031 and bucket<.002 and cam<.0001
    for sound in sc.sequence_editor.strips:
        assert sound.sound.packed_file and hashlib.sha256(sound.sound.packed_file.data).hexdigest()==sc[sound.name]
    sc.frame_set(1);bpy.context.window.scene=saved
    return dict(scene=NAME,cameras=17,frames=COUNT,sounds=3,tests=count,error_cm=err,bucket_cm=bucket,eye_m=cam,
                sources=[sc[n+'GLB'] for n in ARTISANS])

if __name__=='__main__':
    bpy.ops.wm.open_mainfile(filepath=str(ROOT/'SourceAssets/Architecture/RainOnTheBian.blend'),load_ui=False)
    s=bpy.context.scene
    tracks=prepare(s,bpy.data.texts.new('Fair programme'))
    bpy.ops.file.pack_all()
    print(verify(),flush=True)
