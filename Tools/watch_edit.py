"""Animation workbench for the High Watch. Shares city geometry and the Night Post costume."""
from pathlib import Path
from math import pi, atan2, sin, cos, radians, exp, hypot, asin
from mathutils import Vector as Vec, Quaternion
import bpy,numpy as np,sys,json,hashlib
sys.path.insert(0,str(Path(__file__).resolve().parent))
import watch as w,watch_path as cable
from wing_edit import group,plot
ROOT=Path(__file__).resolve().parents[1]
TRACK=ROOT/'SourceAssets/Characters/FerryRunner/Prepared/Watch01/FerryRunner.glb'
ACTOR=ROOT/'Distribution/Workshop/NightPost.blend'
SOUND=ROOT/'SourceAssets/Audio/Prepared'
NAME='The High Watch'
CAST='01   Courier and clothing'
RIDE=264
COUNT=642
FPS=30

def pos(p):return Vec((p[0],-p[1],p[2]))
START=pos(w.OUT)
END=pos(w.LOW)
X=(END-START);X.z=0.
length=X.length
X.normalize()
Y=Vec((X.y,-X.x,0))
Z=Vec((0,0,1))
yaw=atan2(X.y,X.x)
PIN=pos((34.5,-31.91,16.858))
CAST_AT=pos((34.5,-30.84,16.858))
CUT=49
def ring(age):
    t=max(age,0.)
    env=1.-cable.ease(t,6.31,7.39)
    tilt=-radians(6.1)*sin(5.91*t)*exp(-t*1.07)*env
    if age<-.375:o=.186+.26*cable.ease(age,-.774,-.375)
    elif age<0.:o=.446*sin(-age*pi/2/.375)
    else:o=.186+(-.186*cos(6.5*t)+.06*sin(13.*t))*exp(-6.*t)*env
    a=asin(o/.989)
    return tilt,PIN+Vec((0,o,-.989*cos(a))),a

def rigging(t):
    u=cable.phase(t)
    rise=cable.raise_roller(t)
    if t>=6.:
        u=1.-cable.ease(t-6.,.835,6.23)
        rise=0.
    feet=START.lerp(END,u)-Z*(4*cable.SAG*u*(1-u))
    shaft=feet+X*cable.DX+Z*cable.HEIGHT
    hand=feet+X*cable.DX+Z*(cable.PALM+rise)
    def rate(q):return -w.TOP-4*cable.SAG*(1-2*q)
    theta=atan2(rate(u),length)
    wheel=shaft+(Z*cos(theta)-X*sin(theta))*.137
    def scale(q):return hypot(length,rate(q))
    roll=u*(scale(0)+4.*scale(u*.5)+scale(u))/(6.*.126)
    long=(shaft.z-.24-hand.z)
    return feet+Z*rise,shaft,hand,wheel,roll,long

def courier(sc):
    assert hashlib.sha256(ACTOR.read_bytes()).hexdigest()==json.loads(ACTOR.with_suffix('.json').read_text())['sha256']
    assert hashlib.sha256(TRACK.read_bytes()).hexdigest()==json.loads(TRACK.with_name('motion.json').read_text())['sha256']
    with bpy.data.libraries.load(str(ACTOR),link=False) as (src,dest):
        assert CAST in src.collections
        dest.collections=[CAST]
    c=dest.collections[0]
    sc.collection.children.link(c)
    rig=next(o for o in c.objects if o.type=='ARMATURE')
    tube=next(o for o in c.objects if o.name.startswith('DispatchCase'))
    tube.animation_data_clear()
    tube.hide_render=False;tube.hide_viewport=False
    assert len(rig.pose.bones)==23 and len(c.objects)==5
    rig.name='The river courier'
    anim=rig.animation_data
    gaze=next(s.action for s in anim.nla_tracks[0].strips if s.name=='Gaze')
    rest=next(s.action for s in anim.nla_tracks[0].strips if s.name=='Rest')
    for track in list(anim.nla_tracks):anim.nla_tracks.remove(track)
    prev=set(bpy.data.objects)
    clips=set(bpy.data.actions)
    bpy.ops.import_scene.gltf(filepath=str(TRACK),bone_heuristic='BLENDER')
    roller=next(a for a in bpy.data.actions if a not in clips and a.name.startswith('Roller'))
    temp=[o for o in bpy.data.objects if o not in prev]
    source=next(o for o in temp if o.type=='ARMATURE')
    for b in rig.data.bones:
        assert (b.head_local-source.data.bones[b.name].head_local).length<.00001
    for ob in temp:bpy.data.objects.remove(ob,do_unlink=True)
    base=anim.nla_tracks.new();base.name='Settle'
    neutral=base.strips.new('Prepare hands',RIDE-75,rest)
    neutral.extrapolation='NOTHING'
    track=anim.nla_tracks.new();track.name='Bell and line'
    g=track.strips.new('Survey',1,gaze)
    g.scale=1.25
    g.repeat=(RIDE-1)/(gaze.frame_range[1]-gaze.frame_range[0])/g.scale
    g.frame_end=RIDE-.005
    g.blend_out=13.
    g.extrapolation='NOTHING'
    h=track.strips.new('Ride',RIDE,roller)
    h.extrapolation='NOTHING'
    assert abs(h.frame_end-RIDE-180)<.001,(h.frame_end,roller.frame_range[:])
    settle=track.strips.new('Catch breath',RIDE+181,rest)
    settle.action_frame_start=rest.frame_range[0]+47.
    settle.extrapolation='NOTHING'
    r=track.strips.new('At the quay',int(settle.frame_end)+1,rest)
    r.repeat=3.
    r.extrapolation='HOLD_FORWARD'
    root=bpy.data.objects.new('Route',None)
    c.objects.link(root)
    root.rotation_euler.z=yaw+pi/2.
    for ob in c.objects:
        if ob!=root and not ob.parent:ob.parent=root
    pts=[rigging(i/FPS)[0] for i in range(181)]
    plot(root,RIDE,dict(location=pts))
    return rig

def objects(sc,kit):
    p=group('Signal and travelling gear',sc.collection)
    def take(key,label):
        src=kit[key]
        o=src.copy()
        o.name=label
        p.objects.link(o)
        o.rotation_mode='XYZ'
        o.location=(0,0,0)
        o.rotation_euler=(0,0,yaw)
        return o
    bell=take('WatchBell','Swinging bronze')
    bell.location=pos((34.50,-30.84,16.858))
    ram=take('WatchRam','Elm striker')
    frames=[ring(0. if i==26 else (i-1)/FPS-.813) for i in range(1,254)]
    plot(bell,1,dict(rotation_euler=[(q,0,0) for q,p,r in frames]))
    plot(ram,1,dict(location=[p for q,p,r in frames],rotation_euler=[(0,0,0) for p in frames]))
    for off,label in [(.336,'Aft falls'),(-.24,'Fore falls')]:
        ties=take('WatchHangers',label)
        ties.location=PIN+Vec((0,off,0))
        plot(ties,1,dict(rotation_euler=[(r,0,0) for q,p,r in frames]))
    carriage=take('WatchTraveller','Cast fork')
    wheel=take('WatchSheave','The sheave')
    pts=[rigging(i/FPS) for i in range(COUNT-RIDE+1)]
    plot(carriage,RIDE,dict(location=[row[1] for row in pts]))
    plot(wheel,RIDE,dict(location=[row[3] for row in pts],rotation_euler=[(0,row[4],yaw) for row in pts]))
    for name,s in [('Left',-1.),('Right',1.)]:
        grip=take('WatchHandle',name+' grip')
        rope=take('WatchDrop',name+' fall')
        pts0=[row[2]+Y*s*cable.HALF for row in pts]
        plot(grip,RIDE,dict(location=pts0))
        plot(rope,RIDE,dict(location=pts0,scale=[(1.,1.,row[5]) for row in pts]))
    return p

def compare(sc,rig,ids):
    data=np.load(ROOT/'QA/WatchTruth.npz')
    err=0.;grip=0.;worst=None
    src=list(map(str,data['bones']))
    for i in ids:
        sc.frame_set(RIDE+int(i))
        graph=bpy.context.evaluated_depsgraph_get()
        body=rig.evaluated_get(graph)
        joints=np.array([tuple(body.matrix_world@body.pose.bones[b].head) for b in src])
        hands=np.array([tuple(sc.objects[n+' grip'].evaluated_get(graph).matrix_world.translation)
                        for n in ['Left','Right']])
        ref=data['keypoints'][i]
        dif=np.linalg.norm(joints-ref[:-2],axis=1)*100
        grip=max(grip,np.linalg.norm(hands-ref[-2:],axis=1).max()*100)
        if i in (0,1,44,103,179,180) and dif.max()>.01:
            print('MISMATCH',i,dif.max(),src[int(dif.argmax())],flush=True)
        if dif.max()>err:err=float(dif.max());worst=(i,src[int(dif.argmax())])
    print('Line fidelity',len(ids),len(src),worst,err,grip,flush=True)
    assert err<.026 and grip<.004
    return dict(frames=len(ids),joints=len(ids)*len(src),joint_cm=err,grip_cm=float(grip))

def sounding(sc,frames):
    # Project the real elm tip and striking boss onto the bell's moving
    # contact plane. Test all four pins on the balanced log separately.
    tip=Vec((0.,-.539,0.))
    disk=Vec((0.,.531,-.989))
    for item,point in [('Elm striker',tip),('Swinging bronze',disk)]:
        mesh=sc.objects[item].data
        from mathutils.bvhtree import BVHTree
        tree=BVHTree.FromPolygons([q.co for q in mesh.vertices],[p.vertices[:] for p in mesh.polygons])
        assert tree.find_nearest(point)[-1]<.000025,(item,tree.find_nearest(point))
    separation=[];pins=[]
    for i in frames:
        sc.frame_set(i)
        dg=bpy.context.evaluated_depsgraph_get()
        def world(label):return sc.objects[label].evaluated_get(dg).matrix_world
        a=world('Elm striker');b=world('Swinging bronze')
        separation.append((100.*(b.inverted()@(a@tip)-disk).y,i))
        for y,label in [(.336,'Aft falls'),(-.24,'Fore falls')]:
            c=world(label)
            for x in [.121,-.121]:
                pins.append(100.*((c@Vec((x,0,-.989)))-(a@Vec((x,y,0.)))).length)
    gap,frame=min(separation)
    assert abs(gap)<.001 and frame==26 and max(pins)<.001,(gap,frame,max(pins))
    result=dict(cue=frame,contact_cm=gap,other_min_cm=min(g for g,i in separation if i!=26),
                max_error_cm=max(pins),pins=len(pins),frames=len(separation))
    print('BIAN Striker',result,flush=True)
    return result

def quick():
    import bian_watch
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    sc.render.fps=30
    sc.frame_end=COUNT
    rig=courier(sc)
    kit={m.name:m.build() for m in bian_watch.traveller()+bian_watch.striker()+[bian_watch.bell()]}
    objects(sc,kit)
    record=compare(sc,rig,range(181))
    record['strike']=sounding(sc,range(1,254))
    (ROOT/'QA/WatchRig.json').write_text(json.dumps(record,indent=1))


def camera(i):
    """Return camera and subject in Blender axes. FOV in degrees."""
    t=(i-1.)/30.
    if i<RIDE:
        if i<CUT:
            s=cable.ease(t,0.,1.695)
            return (CAST_AT+pos((-1.21+.37*s,-2.06-.14*s,-.87+.27*s)),
                    CAST_AT+pos((0.,-.54+.10*s,-.92+.21*s)),58.-3.*s,0.)
        u=cable.ease(t,1.60,8.58)
        v=sin(u*pi)**2
        a=-1.342-3.588*u
        reach=2.57+v*17.43
        return (START+pos((cos(a)*reach,sin(a)*reach,1.68+6.94*v)),
                START+pos((-1.17+4.34*v,1.17-u*2.08,1.19-v*1.42)),65.+v*8.,0.)
    t=(i-RIDE)/30.
    if t<=6:
        feet=rigging(t)[0]
        flight=cable.ease(t,.38,2.74)*(1.-cable.ease(t,3.33,5.72))
        change=cable.ease(t,1.48,5.882)
        fall=cable.ease(t,1.28,4.15)*(1.-cable.ease(t,4.28,5.38))
        side=2.02-2.41*change+flight*1.21
        eye=feet-X*(1.01+2.15*change+flight*.81)+Y*side+Z*(1.72+flight*2.02+fall*.91)
        target=feet+X*(.46+flight*1.17)+Z*(1.02-.82*flight)
        return eye,target,73.+flight*5.+change,-flight*3.6
    u=cable.ease(t,6.5,12.2)
    place=rigging(t)[1]
    eye=END+X*(.47+3.13*u)+Y*(5.83+2.24*u)+Z*(1.623+4.847*u)
    target=END.lerp(place,.324+.615*u)+Z*(1.0-.167*u)
    return eye,target,56.+9.*u,0.

def lenses(sc):
    views=group('Crossing views',sc.collection)
    for name,start,end in [('On the hour',1,CUT-1),('Watch over the river',CUT,RIDE-1),('The descent',RIDE,RIDE+180),
                           ('Counterweight',RIDE+181,COUNT)]:
        lens=bpy.data.cameras.new(name)
        lens.sensor_fit='HORIZONTAL';lens.sensor_width=36.
        lens.clip_start=.042;lens.clip_end=750.
        ob=bpy.data.objects.new(name,lens)
        views.objects.link(ob)
        ob.rotation_mode='QUATERNION'
        points=[];angles=[];mm=[]
        for i in range(start,end+1):
            p,target,fov,bank=camera(i)
            points.append(p)
            rot=(target-p).to_track_quat('-Z','Y')@Quaternion((0,0,1),-radians(bank))
            if angles and rot.dot(angles[-1])<0:rot.negate()
            angles.append(rot)
            mm.append([18./np.tan(radians(fov*.5))])
        plot(ob,start,dict(location=points,rotation_quaternion=angles))
        plot(lens,start,dict(lens=mm))
        marker=sc.timeline_markers.new(name,frame=start)
        marker.camera=ob
        if start==1:sc.camera=ob

def prepare(city,guide):
    from bian_finish import air
    sc=bpy.data.scenes.new(NAME)
    sc.unit_settings.system='METRIC'
    sc.world=city.world.copy()
    sc.world.name='High clouds'
    for child in city.collection.children:
        if child.name!='Views':sc.collection.children.link(child)
    sc.render.resolution_x=1920
    sc.render.resolution_y=1080
    sc.render.resolution_percentage=100
    sc.render.filepath='//Review/Watch'
    sc.render.image_settings.file_format='PNG'
    sc.render.engine='CYCLES'
    sc.cycles.samples=16
    sc.cycles.use_denoising=True
    sc.cycles.max_bounces=4
    sc.cycles.diffuse_bounces=2
    sc.view_settings.view_transform='AgX'
    sc.view_settings.look='AgX - Medium High Contrast'
    sc.view_settings.exposure=.143
    sc.render.fps=FPS;sc.frame_start=1;sc.frame_end=COUNT
    air(sc)
    saved=bpy.context.window.scene
    bpy.context.window.scene=sc
    kit={o.name[3:]:o for o in bpy.data.scenes['Joinery'].objects if o.type=='MESH'}
    rig=courier(sc)
    sc['watch_actor']=rig.name
    sc['watch_source']=hashlib.sha256(TRACK.read_bytes()).hexdigest()
    sc['watch_kit']=hashlib.sha256(ACTOR.read_bytes()).hexdigest()
    objects(sc,kit)
    lenses(sc)
    seq=sc.sequence_editor_create();sounds=[]
    for key,channel,start in [('WatchBell',1,26),('Flywheel',2,RIDE)]:
        path=SOUND/('S_'+key+'.wav')
        strip=seq.strips.new_sound(key,str(path),channel=channel,frame_start=start)
        strip.volume=.8
        sc[key]=hashlib.sha256(path.read_bytes()).hexdigest()
        sounds.append(strip.sound)
    sc.frame_set(1)
    bpy.context.window.scene=saved
    guide.write('\n城头晚钟　　4 个镜头，21.4 秒，每秒 30 帧\n')
    guide.write('从第 1 帧看撞钟，从第 264 帧看滑降。空车从第 470 帧上行。\n')
    guide.write('在 The river courier 的非线性动画轨道调整姿态，Route 控制滑降路线。索与轮分别使用独立曲线。\n')
    guide.write('角色和骨架由 Tripo 生成，记录在项目台账内。雨衣和滑车动作由本项目制作。\n')
    guide.write('两段音效分别封装在不同音轨。此场景中，街市行人暂时停留。\n')
    return sounds

def verify():
    sc=bpy.data.scenes[NAME]
    saved=bpy.context.window.scene
    bpy.context.window.scene=sc
    assert len(sc.timeline_markers)==4 and sc.frame_end==COUNT
    rig=sc.objects[sc['watch_actor']]
    report=compare(sc,rig,[0,1,5,14,23,26,31,48,53,68,79,84,90,97,101,106,110,126,134,144,150,165,178,179,180])
    report['strike']=sounding(sc,[1,3,6,12,16,19,21,24,25,26,27,33,42,48,53,67,72,98,145,208,253,640])
    for s in sc.sequence_editor.strips:
        assert s.sound.packed_file and hashlib.sha256(s.sound.packed_file.data).hexdigest()==sc[s.name]
    for i in [1,25,26,61,105,173,262,263,RIDE,RIDE+90,RIDE+180,RIDE+181,505,547,600,642]:
        sc.frame_set(i)
        graph=bpy.context.evaluated_depsgraph_get()
        cam=sc.camera.evaluated_get(graph)
        eye,at,fov,roll=camera(i)
        assert (cam.matrix_world.translation-eye).length<.0001
        axis=cam.matrix_world.to_quaternion()@Vec((0,0,-1))
        assert (axis-(at-eye).normalized()).length<.0001
        assert abs(cam.data.lens-18./np.tan(radians(fov*.5)))<.001
        shaft=sc.objects['Cast fork'].evaluated_get(graph)
        assert (shaft.matrix_world.translation-rigging((i-RIDE)/30.)[1]).length<.0001
    sc.frame_set(1)
    bpy.context.window.scene=saved
    return dict(scene=NAME,frames=COUNT,cameras=4,effects=2,actor=sc['watch_kit'],motion=sc['watch_source'],checks=report)

if __name__=='__main__':quick()
