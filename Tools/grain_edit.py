"""A Handspan to Spare. Real-time keys without drivers for the Blender workshop."""
from pathlib import Path
from math import radians,pi,sin,cos,tan,floor,ceil
import bpy,sys,json,hashlib,numpy as np
from mathutils import Vector as V,Quaternion
sys.path.insert(0,str(Path(__file__).resolve().parent))
from wing_edit import plot,group,look,world
from grain_lens import clock,PLATES,pike,evaluate,bounds,shot
from grain_rig import *
import river_rehearsal as rehearse
from town import crown
ROOT=Path(__file__).resolve().parents[1]
MUSIC=ROOT/'SourceAssets/Audio/Prepared'
NAME='A Handspan to Spare'
FPS=30
COUNT=round((clock.END-clock.START)*FPS)
TIMES=np.arange(COUNT)/FPS+clock.START
# The wider street crowd remains in the runtime. Import six speakers here.
def xyz(x):return V((x[0],-x[1],x[2]))
def keyrot(d):
    q=V((1.,0.,0.)).rotation_difference(xyz(d).normalized())
    return tuple(q)
def attach(parent,o):
    if parent is not None:o.parent=parent
    return o
def install(sc,kit):
    boat=group('Swift    /    Shipwright',sc.collection)
    def copy(k,label,parent=None):
        obj=kit[k].copy()
        obj.name=label;boat.objects.link(obj)
        attach(parent,obj)
        return obj
    hull=copy('Tidegrain','Swift    /    Waterline')
    spar=copy('TideSpar','Swift    /    Hinged mast',hull)
    pole=copy('TidePole','Swift    /    Sounding pole',hull)
    wheel=copy('TideCrab','Swift    /    Handwheel',hull)
    wheel.location=xyz(WHEEL)
    spar.location=xyz(HINGE)
    sc['hull']=hull.name;sc['mast']=spar.name;sc['pike']=pole.name;sc['wheel']=wheel.name
    hist=[];root=[];p=[];axis=[];drum=[];raised=[]
    for t in TIMES:
        b=clock.vessel(t)
        a,z=pike(b)
        hist.append([b[c] for c in ('x','y','z')])
        root.append([radians(b['roll']),-radians(b['pitch']),-pi/2])
        p.append(a);axis.append(keyrot(z-a))
        drum.append([2*pi*crab(b['sail'],b['fold']),0.,0.])
        raised.append([0.,-radians(ANGLE)*b['fold'],0.])
    plot(hull,1,dict(location=world(np.array(hist)),rotation_euler=root))
    plot(spar,1,dict(rotation_euler=raised))
    plot(wheel,1,dict(rotation_euler=drum))
    pole.rotation_mode='QUATERNION'
    plot(pole,1,dict(location=world(np.array(p)),rotation_quaternion=axis))
    table=[list(groups(clock.sail(t))) for t in TIMES]
    members=[]
    for j,(mesh,*_) in enumerate(table[0]):
        if j==0:continue
        o=copy(mesh,'Swift    /    %02d    '%j+mesh[4:],spar)
        frames=[row[j] for row in table]
        plot(o,1,dict(location=world(np.array([row[1] for row in frames])),
                      rotation_euler=[[0.,-row[2],0.] for row in frames],scale=[row[3] for row in frames]))
        members.append(o.name)
    sc['folds']=json.dumps(members)
    for x,y,z in [(4.77,.78,2.02),(2.34,-1.22,2.24),(-.173,-.885,1.363),(-.173,.885,1.363),(-4.42,-.896,1.47),(-4.42,.896,1.47)]:
        f=bpy.data.lights.new('Under the shelter',type='POINT')
        f.energy=16.4;f.color=(1.,.434,.168);f.shadow_soft_size=.19
        lamp=bpy.data.objects.new('Pilot lamp',f)
        boat.objects.link(lamp);attach(hull,lamp);lamp.location=xyz((x,y,z))
    return hull
def player(sc,col,hull,entry):
    serial=entry['id']
    rev,clip={'B213':('Tide01','ShoreUp'),'B214':('Windlass01','Windlass'),
              'B215':('r01','Call'),'B216':('r01','Wave'),'B109':('r01','Call'),'B01':('r01','Point')}[serial]
    name=entry['skin']
    path=ROOT/'SourceAssets/Characters'/name/'Prepared'/rev/(name+'.glb')
    meta=json.loads(path.with_name('motion.json').read_text())
    cast=rehearse.import_cast(sc,col,entry,path,meta,clip)
    pivot=cast[1]
    if serial in ('B213','B214','B109'):
        pt={'B213':HELMS[0],'B214':HELMS[1],'B109':(-4.55,.03,.868)}[serial]
        attach(hull,pivot)
        pivot.location=xyz(pt)
        pivot.rotation_euler.z=pi*.5+radians(58. if serial=='B213' else 0.)
    else:
        x,y=entry['places'][0][:2]
        pivot.location=xyz((x,y,crown(x)+.009))
        # Face the bow, with limited neck change on the water side.
        yaw=np.unwrap(np.arctan2(np.array([clock.y(t)+3.24-y for t in TIMES]),3.15-x))
        plot(pivot,1,dict(rotation_euler=[[0.,0.,pi*.5-w] for w in yaw]))
    def phase(t,duration):
        if serial=='B213':
            if t<=39.:return (t-3.)/36.
            return ((t-39.)*59./(clock.LOOP-36.)%1.)/18.
        if serial=='B214':return crab(clock.sail(t),clock.spar(t))*4.%1.
        return ((t-clock.START)*(FPS/duration)*entry['timing']+entry['phase'])%1.
    return rehearse.bind(col,entry,cast,clip,TIMES,phase)

def cameras(sc):
    rehearse.cameras(sc,'Swift',PLATES,TIMES,shot,evaluate)

def sound(sc):
    strips=[('S_RiverSwift',1,.421),('S_Belay',1,.459),('S_ArchWake',1,.419)]
    for t,role in [(4.11,'SwiftWarning'),(7.946,'BelowTheArch'),(11.229,'B214'),(15.186,'B213'),
                   (18.988,'JustOneFoot'),(31.416,'B216')]:
        strips.append(('VO_'+role,round((t-clock.START)*FPS)+1,.913))
    return rehearse.sound(sc,strips)

def prepare(city,guide):
    from bian_finish import air
    sc=bpy.data.scenes.new(NAME)
    sc.unit_settings.system='METRIC'
    sc.world=city.world.copy();sc.world.name='Swift    /    Mists'
    b=canal.vessel(0,0.)
    skip=[xyz((b['x'],b['y'],b['z'])),xyz(canal.mast(b)[0])]
    river=group('Swift    /    Other traffic',sc.collection)
    removed=[]
    for child in city.collection.children:
        if child.name=='Views':continue
        if child.name!='River':
            sc.collection.children.link(child)
            continue
        for obj in child.objects:
            if any((obj.location-pos).length<.012 for pos in skip):removed.append(obj.name)
            else:river.objects.link(obj)
    assert len(removed)==2,removed
    sc.render.resolution_x=1920;sc.render.resolution_y=1080
    sc.render.resolution_percentage=100;sc.render.filepath='//Review/Swift'
    sc.render.image_settings.file_format='PNG';sc.render.engine='CYCLES'
    sc.cycles.samples=16;sc.cycles.use_denoising=True;sc.cycles.max_bounces=5
    sc.cycles.transparent_max_bounces=14
    sc.view_settings.view_transform='AgX'
    sc.view_settings.look='AgX - Medium High Contrast'
    sc.view_settings.exposure=.08
    sc.render.fps=FPS;sc.frame_start=1;sc.frame_end=COUNT
    air(sc)
    previous=bpy.context.window.scene;bpy.context.window.scene=sc
    kit={o.name[3:]:o for o in bpy.data.scenes['Joinery'].objects if o.type=='MESH'}
    hull=install(sc,kit)
    col=group('Swift    /    Voices on the Bian',sc.collection)
    actors=json.loads((ROOT/'Content/River/Data/Riverfolk.json').read_text(encoding='utf8'))['residents']
    for j in (213,214,215,216,109,1):player(sc,col,hull,actors[j-1])
    cameras(sc)
    sounds=sound(sc)
    guide.write('\n一掌之隙　　17 个镜头，42.55 秒，每秒 30 帧\n')
    guide.write('虹桥北面，满载粮食的船只扬帆入河。桅杆缓缓放下，船工把撑篙抵在铁箍上。\n')
    guide.write('帆装由十六片活动帆面、九道竹骨、两根绳、一架八销绞盘组成。长篙长度始终不变。在 Voices on the Bian 选取六位说话的人，查看各自动画轨道与镜头的时间关系。\n')
    guide.write('普通话配音由 ElevenLabs 为本项目生成。船体、帆具、纹样、音效与配乐为原创。人物由 Tripo 生成，使用本项目和 Quaternius 公有领域动作库的动作。其余的船只与天气在游戏中演算。\n')
    sc.frame_set(1);bpy.context.window.scene=previous
    return sounds
def verify():
    sc=bpy.data.scenes[NAME]
    prev=bpy.context.window.scene
    bpy.context.window.scene=sc
    # Objects linked into this scene can still carry identity transforms right after
    # reload at the saved frame. Advance time before going back to frame one.
    sc.frame_set(2)
    bpy.context.evaluated_depsgraph_get().update()
    sc.frame_set(1)
    assert len(sc.timeline_markers)==len(PLATES)
    objects=sc.objects
    hull=objects[sc['hull']]
    pikeobj=objects[sc['pike']]
    spar=objects[sc['mast']]
    front=objects[sc['B213']]
    rear=objects[sc['B214']]
    assert all(len(objects[sc[k]].pose.bones)==23 for k in ('B109','B01','B213','B214','B215','B216'))
    leaves=[objects[n] for n in json.loads(sc['folds'])]
    assert len(leaves)==27
    gaps=[0.]*6
    checks=0
    for i in sorted(set([*range(0,COUNT,21),*range(332,492,3),COUNT-1])):
        t=TIMES[i]
        sc.frame_set(i+1)
        vessel=clock.vessel(t)
        a,z=pike(vessel)
        end=pikeobj.matrix_world@V((4.244,0.,0.))
        q=xyz(canal.where(vessel,z))
        gaps[0]=max(gaps[0],(end-q).length)
        view=evaluate(shot(t),t)
        gaps[1]=max(gaps[1],(sc.camera.matrix_world.translation-xyz(view[0])).length)
        for j in range(8):
            top,upper,lower,bottom=leaves[j*3:j*3+4]
            gaps[2]=max(gaps[2],(upper.matrix_world@V((0,0,-PLEAT))-lower.matrix_world.translation).length,
                    (lower.matrix_world@V((0,0,-PLEAT))-bottom.matrix_world.translation).length)
        for key in ['B213','B214']:
            rig=objects[sc[key]]
            n=rig.animation_data.nla_tracks[0].strips[0]
            span=n.action.frame_range
            k=(n.strip_time-span[0])/(span[1]-span[0])
            if key=='B213':
                expect=(t-3.)/36. if t<=39. else ((t-39.)*59./(clock.LOOP-36.)%1.)/18.
                gaps[3]=max(gaps[3],abs(k-expect))
            else:
                expect=crab(vessel['sail'],vessel['fold'])*4.%1.
                gaps[4]=max(gaps[4],abs(k-expect))
        want=xyz(canal.where(vessel,on_axis((0.,0.,6.967),radians(ANGLE)*vessel['fold'])))
        gaps[5]=max(gaps[5],(spar.matrix_world@V((0.,0.,6.967))-want).length)
        checks+=1
    sounds=list(sc.sequence_editor.strips)
    assert len(sounds)==9
    for item in sounds:
        if item.sound.packed_file:
            assert hashlib.sha256(item.sound.packed_file.data).hexdigest()==sc[item.name]
    print('BIAN Swift distances and poses',gaps,flush=True)
    assert max(gaps)<.00018,gaps
    paths=[n.image.filepath for n in bpy.data.materials['Mat_SwiftLoom'].node_tree.nodes if n.type=='TEX_IMAGE']
    assert len(paths)>=2
    sc.frame_set(1);bpy.context.window.scene=prev
    return dict(name=NAME,frames=COUNT,plates=len(PLATES),samples=checks,speakers=6,channels=len(sounds),cloth=len(leaves),
                cap_m=gaps[0],eye_m=gaps[1],hinge_m=gaps[2],front_nla=gaps[3],wheel_nla=gaps[4],tip_m=gaps[5])
if __name__=='__main__':
    bpy.ops.wm.open_mainfile(filepath=str(ROOT/'SourceAssets/Architecture/RainOnTheBian.blend'),load_ui=False)
    guide=bpy.data.texts.new('Swift    /    Production')
    prepare(bpy.context.scene,guide)
    checks=verify()
    (ROOT/'QA/GrainEdit.json').write_text(json.dumps(checks,indent=1))
    print(checks,flush=True)
