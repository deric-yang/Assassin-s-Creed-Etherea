"""Two Kingfishers, an editable rehearsal alongside the working city.
Threads from the bar pivot to the same bearing in all 1,140 frames.
Camera positions come from the file read by UE, not a second animation.
"""
from pathlib import Path
import sys,json,bpy,numpy as np,hashlib
from math import radians,cos,sin,pi
from mathutils import Vector as V,Quaternion,Matrix
sys.path.insert(0,str(Path(__file__).resolve().parent))
from wing_edit import group,plot
from halcyon_score import STAND,VOICE,KEELS,HINGE,HALF,WATER,CABLE,DECK
from halcyon_keys import ROOT,PLATES,sample,evaluate,shot,SPAN
import river_rehearsal as rehearsals

NAME='Two Kingfishers'
WORK=ROOT/'QA/Halcyon/Actors'
FPS=30
COUNT=round(SPAN*FPS)
TIMES=np.arange(COUNT)/FPS
HULLS=['Oriole','Turquoise']
def xyz(p):return V((p[0],-p[1],p[2]))
def origin(i):return xyz((*KEELS[i],WATER))
def local(p):return V((-p[1],-p[0],p[2]))
def item(sc,kit,col,name,tag):
    o=kit[name].copy()
    o.name='Kingfishers    /    '+tag
    col.objects.link(o)
    sc[tag]=o.name
    return o
def rigging(sc,kit,k,curve):
    label=HULLS[k]
    deck=group('Kingfishers    /    '+label,sc.collection)
    hull=item(sc,kit,deck,label+'Barge',label)
    hull.location=origin(k)
    hull.rotation_euler.z=-pi/2
    bar=item(sc,kit,deck,'BirdPerch',label+' perch')
    bar.parent=hull
    plot(bar,1,dict(location=[xyz(a[1:4]) for a in curve],
                    rotation_euler=[(0.,-radians(a[0]),0.) for a in curve]))
    for j,part in enumerate(('Port','Starboard')):
        wing=item(sc,kit,deck,label+part,label+' '+part)
        wing.parent=hull
        s=1.-2.*j
        wing.location=V((-.131,-s*.193,HINGE+.571))
        lift=12.+.234*abs(curve[:,0])+.024*abs(curve[:,16])+6.4*np.exp(-6.*(curve[:,14]-curve[:,15])**2)
        plot(wing,1,dict(rotation_euler=[(s*radians(a),0.,0.) for a in lift]))
    # A warm eye at each end and the reflected lantern at the feather tips.
    for x,y,z,power,jade in ((1.13,(-.99 if k else .99),1.76,46.,k),
                             (-3.98,(.85 if k else -.85),2.17,68.,False),
                             (.78,(-.71 if k else .71),5.64,44.,k)):
        light=bpy.data.lights.new(label+' wick','POINT')
        light.color=(.324,.981,.879) if jade else (1.,.482,.168)
        light.shadow_soft_size=.19
        light.energy=power
        point=bpy.data.objects.new(label+' light',light)
        point.location=xyz((x,y,z))
        point.parent=hull
        deck.objects.link(point)
def props(sc,kit,players,name,i):
    for side in ('lr' if i==0 else 'l'):
        stick=i==0
        piece=item(sc,kit,players,'ReboundStick' if stick else 'BlossomPipe','Rebound '+side if stick else 'Dizi')
        points=np.load(WORK/(name+side+'.npy'))
        piece.rotation_mode='QUATERNION'
        base=origin(i)+local((STAND,0.,DECK))
        q=np.array([V((1.,0.,0.)).rotation_difference(V(u).normalized()) for u in points[:,3:]])
        q[1:]*=np.cumprod(np.where(np.sum(q[1:]*q[:-1],axis=1)<0.,-1.,1.))[:,None]
        plot(piece,1,dict(location=points[:,:3]+np.array(base),rotation_quaternion=q))
def player(sc,kit,col,entry,j,paths,derivatives):
    serial=entry['id']
    name=entry['skin']
    role=('Somersault','Somersault','Rebound','RiverPipe','Call','Point')[j]
    if j<4:
        path=WORK/(name+'.glb')
        meta=derivatives[name]
    else:
        path=ROOT/'SourceAssets/Characters'/name/'Prepared/r01'/(name+'.glb')
        meta=json.loads(path.with_name('motion.json').read_text())
    cast=rehearsals.import_cast(sc,col,entry,path,meta,role)
    pivot=cast[1]
    sc[serial+' origin']=pivot.name
    if j<2:
        samples=paths[j]
        plot(pivot,1,dict(location=[origin(j)+local(a[4:7]) for a in samples],
                          rotation_euler=[(-radians(a[7]),0.,-radians(a[8])) for a in samples]))
    elif j<4:
        pivot.location=origin(j-2)+local((STAND,0.,DECK))
        props(sc,kit,col,name,j-2)
    else:
        x,y,_,_,yaw=entry['places'][0]
        pivot.location=xyz((x,y,-.36))
        pivot.rotation_euler.z=pi*.5-radians(yaw)
    def phase(t,total):
        return (t/SPAN if j<4 else (t*FPS*entry['timing']/total+entry['phase'])%1.)
    rig=rehearsals.bind(col,entry,cast,role,TIMES,phase)
    if j==5:
        # All Fisher bind joints have identity rotations. The bone heuristic
        # in Blender may change the rest axes, so express the cloth there.
        name='spine_03'
        cape=item(sc,kit,col,'SedgeMantle','Rain cape')
        cape.parent=rig
        cape.parent_type='BONE'
        cape.parent_bone=name
        bone=rig.data.bones[name]
        tip=bone.matrix_local @ Matrix.Translation((0.,bone.length,0.))
        cape.matrix_basis=tip.inverted() @ Matrix.Translation(bone.head_local)
    return rig

def prepare(city,guide):
    from bian_finish import air
    sc=bpy.data.scenes.new(NAME)
    sc.unit_settings.system='METRIC'
    sc.world=city.world.copy();sc.world.name='Kingfishers    /    Mists'
    for child in city.collection.children:
        if child.name!='Views':sc.collection.children.link(child)
    sc.render.resolution_x=1920;sc.render.resolution_y=1080
    sc.render.resolution_percentage=100;sc.render.filepath='//Review/Kingfishers'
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
    paths=[np.array([sample(k,t) for t in TIMES]) for k in (0,1)]
    for i in range(2):rigging(sc,kit,i,paths[i])
    players=group('Kingfishers    /    Six voices',sc.collection)
    refs=json.loads((WORK/'sources.json').read_text())
    actors=json.loads((ROOT/'Content/River/Data/Riverfolk.json').read_text(encoding='utf8'))['residents']
    for j in range(6):player(sc,kit,players,actors[216+j],j,paths,refs)
    rehearsals.cameras(sc,'Kingfishers',PLATES,TIMES,shot,evaluate)
    strips=[('S_'+s,1,g) for s,g in zip(('KingfisherReed','KingfisherDrum','AmberCascade','AzureCascade'),(.478,.514,.498,.364))]
    strips+=[('VO_B'+str(n),1+round(t*FPS),.975) for t,n in VOICE]
    sounds=rehearsals.sound(sc,strips)
    guide.write('\n双翠入水　　20 个镜头，38 秒，每秒 30 帧\n')
    guide.write('两位飞人赌一碗面，看谁入水时水花小。看他们收荡、腾空、入水，再攀回船上。荡杆升起时，留意配重羽饰的转向。\n')
    guide.write('六名演员、十条音轨、四组表演机关共用同一计时。配音由 ElevenLabs 生成。人物由 Tripo 生成，手掌和动作由本项目调整。岸边两套手势取自 Quaternius 公有领域动作库。水花、船运与街市在游戏中演算。\n')
    sc.frame_set(1);bpy.context.window.scene=previous
    return sounds

def verify():
    sc=bpy.data.scenes[NAME]
    prev=bpy.context.window.scene
    bpy.context.window.scene=sc
    sc.frame_set(2);bpy.context.evaluated_depsgraph_get().update()
    sc.frame_set(1)
    assert len(sc.timeline_markers)==len(PLATES) and sc.render.fps==FPS
    assert sc.frame_end==COUNT
    def obj(label):return sc.objects[sc[label]]
    for n in range(217,223):assert len(obj('B'+str(n)).pose.bones)==23
    gaps=dict(rope=0.,eye=0.,perch=0.,centre=0.,drum=0.,lens=0.,clock=0.,brooch=0.)
    def check(key,x):gaps[key]=max(gaps[key],abs(float(x)))
    total=0
    cases=set([*range(0,COUNT,18),COUNT-1,*range(418,498,4),*range(621,695,4),*[m.frame-1 for m in sc.timeline_markers]])
    from halcyon_score import ACCENT,STICK,TABLE,RUBBER
    beats={round(t*FPS):side for t,side,power in ACCENT}
    assert max(beats)<COUNT
    cases.update(beats)
    for f in sorted(cases):
        t=TIMES[f]
        sc.frame_set(f+1)
        p,q,theta=evaluate(shot(t),t)
        check('eye',(sc.camera.matrix_world.translation-xyz(p)).length)
        check('lens',sc.camera.data.lens-18./np.tan(radians(theta*.5)))
        for j in range(2):
            row=sample(j,t)
            body=obj('B'+str(217+j)+' origin')
            check('centre',(body.matrix_world.translation-(origin(j)+local(row[4:7]))).length)
            bar=obj(HULLS[j]+' perch')
            check('perch',(bar.matrix_world.translation-origin(j)-local(row[1:4])).length)
            for side in (-HALF,HALF):
                top=bar.matrix_world@V((0.,-side,CABLE))
                check('rope',(top-origin(j)-local((0.,side,HINGE))).length)
            for n in (217+j,219+j):
                strip=obj('B'+str(n)).animation_data.nla_tracks[0].strips[0]
                a,z=strip.action.frame_range
                check('clock',(strip.strip_time-a)/(z-a)-t/SPAN)
        # After switching scenes the original pose may still contain its
        # bind location, even while the evaluated cape is at the true socket.
        graph=bpy.context.evaluated_depsgraph_get()
        tailor=obj('B222').evaluated_get(graph)
        rain=obj('Rain cape').evaluated_get(graph)
        socket=tailor.matrix_world@tailor.pose.bones['spine_03'].head
        check('brooch',(rain.matrix_world.translation-socket).length)
        if f in beats:
            tip=obj('Rebound '+beats[f]).matrix_world@V((STICK,0.,0.))
            check('drum',tip.z-(WATER+DECK+TABLE+RUBBER))
        total+=1
    print('BIAN Kingfishers proof',gaps,flush=True)
    assert max(gaps.values())<.00082,gaps
    sounds=list(sc.sequence_editor.strips)
    assert len(sounds)==10
    records={}
    for cue in sounds:
        digest=sc[cue.name]
        if cue.sound.packed_file:
            assert hashlib.sha256(cue.sound.packed_file.data).hexdigest()==digest
        records[cue.name]=dict(path=cue.sound.filepath,first=cue.frame_start,duration=cue.frame_duration,sha256=digest)
    sc.frame_set(1);bpy.context.window.scene=prev
    return dict(name=NAME,frames=COUNT,plates=len(PLATES),samples=total,speakers=6,channels=len(sounds),
        boats=2,wing_pairs=2,beat_frames=len(beats),max_error=gaps,recordings=records,
        players={n:sc['B'+str(n)+'GLB'] for n in range(217,223)})
if __name__=='__main__':
    bpy.ops.wm.open_mainfile(filepath=str(ROOT/'SourceAssets/Architecture/RainOnTheBian.blend'),load_ui=False)
    guide=bpy.data.texts.new('Kingfishers    /    Production')
    prepare(bpy.context.scene,guide)
    checks=verify()
    (ROOT/'QA/Halcyon/Edit.json').write_text(json.dumps(checks,indent=1))
    print('BIAN',checks['samples'],'checked including',checks['beat_frames'],'drum frames')
