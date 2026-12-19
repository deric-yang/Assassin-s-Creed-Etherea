"""Blender 4.5 scene with measured garment, hat, hands and bone tracks."""
import bpy,numpy as np,sys,json,math,hashlib,argparse,time
from pathlib import Path
from mathutils import Vector
from math import sin,cos,radians
ROOT=Path(__file__).resolve().parents[1]
BAKE=ROOT/'QA/Stride/Windward'
OUT=ROOT/'Distribution/Workshop'
sys.path.insert(0,str(Path(__file__).resolve().parent))
from mien_edit import digest,workspace,lamp,aim
from wing_edit import group

def socket(mat):
    mat.use_nodes=True
    return mat.node_tree.nodes.get('Principled BSDF')
def appear(obj,flags):
    labels=np.flatnonzero(np.r_[True,flags[1:]!=flags[:-1]])
    for i in labels:
        hidden=not bool(flags[i])
        obj.hide_render=obj.hide_viewport=hidden
        for field in ('hide_render','hide_viewport'):
            obj.keyframe_insert(data_path=field,frame=int(i))
def silk(patch):
    # One strip of the same five-hue palette and border motifs as hem_silk.py.
    h,w=512,256
    c=np.empty((h,w*5,4),np.float32)
    y,x=np.meshgrid(1-(np.arange(h)+.5)/h,(np.arange(w)+.5)/w,indexing='ij')
    tau=math.tau
    p=2.*abs(x-.5)
    curl=.826+.059*np.cos(5.2*p)+.014*np.cos(13.*p)
    loom=.944+.08*np.sin(65*x+np.cos(12*y))+.013*np.cos(313*y)
    for i,g in enumerate([.721,.662,.081,.914,.327]):
        tape=i>2
        base=np.array([.006,.012,.025])+np.array([.008,.021,.026])*g
        if tape:base=np.array([.094,.006,.008])+np.array([.223,.012,.001])*g
        seam=np.minimum(np.minimum(x,1.-x)*(.108 if tape else .314),1.-y)
        cord=np.clip((.0023-abs(seam-.0058))/.0011,0.,1.)
        if not tape:cord+=.68*np.clip((.0022-abs(seam-.0182))/.0012,0.,1.)
        rgb=base*loom[...,None]
        if not tape:
            rgb+=np.array([.034,.048,.052])*(np.clip((.014-abs(y-curl))/.007,0.,1.)*(p<.8))[...,None]
        gold=np.array([.319,.174,.05])*(.91+.10*np.cos(tau*y*63.))[...,None]
        rgb=rgb+(gold-rgb)*cord[...,None]
        c[:,i*w:(i+1)*w,:3]=rgb
        c[:,i*w:(i+1)*w,3]=1.
    image=bpy.data.images.new('缂边与绛带',width=w*5,height=h,alpha=False,float_buffer=False)
    image.colorspace_settings.name='Non-Color'
    image.pixels.foreach_set(c.ravel())
    image.pack()
    mat=bpy.data.materials.new('藏青绢与绛纱')
    bs=socket(mat)
    bs.inputs['Roughness'].default_value=.565
    tex=mat.node_tree.nodes.new('ShaderNodeTexImage')
    tex.location=(-350,325)
    tex.image=image
    mat.node_tree.links.new(tex.outputs['Color'],bs.inputs['Base Color'])
    patch.data.materials.append(mat)
def tailoring(col,z):
    points=z['xyz']
    vertices=points[0]
    faces=[]
    uv=[]
    for i in range(5):
        for j in range(13):
            for k in range(12):
                uv.append(((i+.004+.992*k/11)/5, .998-.996*j/12))
                if j==12 or k==11:continue
                a=i*156+j*12+k
                faces.extend([(a,a+1,a+12),(a+1,a+13,a+12)])
    mesh=bpy.data.meshes.new('后襟三片 · 绛带两端')
    mesh.from_pydata(vertices.tolist(),[],faces)
    mesh.update()
    for p in mesh.polygons:p.use_smooth=True
    tex=mesh.uv_layers.new(name='织纹')
    for loop in mesh.loops:tex.data[loop.index].uv=uv[loop.vertex_index]
    patch=bpy.data.objects.new('衣摆 · 逐帧形态',mesh);col.objects.link(patch)
    silk(patch)
    patch.shape_key_add(name='起针',from_mix=False)
    keys=mesh.shape_keys
    keys.use_relative=False
    t=time.monotonic()
    for i,xyz in enumerate(points[1:],start=1):
        k=patch.shape_key_add(name='纬线 %04d'%i,from_mix=False)
        k.data.foreach_set('co',np.ascontiguousarray(xyz.ravel()))
        k.interpolation='KEY_LINEAR'
        if i%500==0:print('pleats',i,round(time.monotonic()-t,2),flush=True)
    # Absolute key intervals accumulate floating-point drift in Blender.
    # Bind each captured frame to its stored time, including hard cuts.
    for i in range(len(points)):
        keys.eval_time=keys.key_blocks[i].frame
        keys.keyframe_insert('eval_time',frame=i)
    for f in keys.animation_data.action.fcurves:
        for k in f.keyframe_points:k.interpolation='LINEAR'
    keys.name='行走衣摆 · 绝对形态键'
    keys.animation_data.action.name='丝绢 · 六十帧'
    return patch
def lightboat(sc,col,z):
    from mathutils import Matrix
    lit=z['lights']
    frames=np.flatnonzero(lit)
    if not len(frames):return
    source=ROOT/'SourceAssets/Architecture/SM_PinwheelLamp.glb'
    bpy.ops.import_scene.gltf(filepath=str(source))
    obj=bpy.data.objects['SM_PinwheelLamp']
    for group in list(obj.users_collection):group.objects.unlink(obj)
    col.objects.link(obj)
    obj.name='纸风车 · 团儿的灯'
    sc['lamp']=obj.name
    sc['lamp_source']=digest(source)
    for material in obj.data.materials:
        kind=material.name.split('.')[0]
        intensity={'Mat_Wick':4.2,'Mat_HempPaper':.82,'Mat_WovenGold':.31}.get(kind)
        if not intensity:continue
        bs=socket(material).inputs
        bs['Emission Strength'].default_value=intensity
        bs['Emission Color'].default_value=(1.,.517,.149,1.)
    obj.rotation_mode='QUATERNION'
    last=None
    cups=z['cup']
    for j in frames:
        mat=Matrix(cups[j].tolist())
        q=mat.to_quaternion()
        if last is not None and q.dot(last)<0.:q.negate()
        obj.location=mat.translation
        obj.rotation_quaternion=last=q
        for attr in ('location','rotation_quaternion'):
            obj.keyframe_insert(attr,frame=int(j))
    appear(obj,lit>0)
    for fc in obj.animation_data.action.fcurves:
        for p in fc.keyframe_points:p.interpolation='CONSTANT' if 'hide' in fc.data_path else 'LINEAR'
    a=np.flatnonzero(lit==2)
    assert len(a)>22
    sc['held']=int(a[len(a)//2])
    # Keep the lens in the same studio space as the recorded traveller.
    # The framing remains stable as the arm reaches across the boat.
    focus=np.mean(z['wick'][a],axis=0)+np.array([.051,-.002,.057])
    cam=bpy.data.cameras.new('木把')
    cam.lens=73.
    o=bpy.data.objects.new('机位 · 扶灯',cam)
    col.objects.link(o)
    o.location=Vector(focus)+Vector((-1.816,-.224,.676))
    aim(o,focus)

def library(sc,actor,record,z):
    assert digest(BAKE/'Takes.glb')==record['archive']
    bpy.ops.import_scene.gltf(filepath=str(BAKE/'Takes.glb'),bone_heuristic='BLENDER')
    rig=next(o for o in bpy.data.objects if o.type=='ARMATURE')
    assert len(rig.data.bones)==23
    raw=list(bpy.data.actions)
    assert len(raw)==55
    for a in raw:a.use_fake_user=True
    for o in bpy.data.objects:
        if o==rig or o.parent==rig:
            for old in list(o.users_collection):old.objects.unlink(o)
            actor.objects.link(o)
        else:o.hide_render=o.hide_viewport=True
    body=next(o for o in rig.children if o.type=='MESH' and o.name.startswith('FerryRunner'))
    hat=bpy.data.objects['RainHat']
    blade=bpy.data.objects['Blackwood']
    shape=body.data.shape_keys
    assert len(shape.key_blocks)==20
    for ob in (rig,hat,shape):
        ad=ob.animation_data
        assert ad.action.name=='Playback'
        for track in list(ad.nla_tracks):ad.nla_tracks.remove(track)
    for o in rig.children:
        if o.type=='MESH':o.data.use_mirror_x=False
    rig.name='行者 · 实机骨架'
    blade.name='玄木剑与鞘'
    body.name='行者 · 衣裳与形貌'
    hat.name='斗笠 · 收放'
    bpy.data.objects['Windward'].name='腰带 · 护臂 · 佩绶'
    for key,obj in [('body',body),('hat',hat),('rig',rig),('blade',blade)]:sc[key]=obj.name
    appear(blade,z['visible'][:,2])
    rig.show_in_front=True
    rig.data.display_type='STICK'
    return rig
def unit(col,title,vertices,faces):
    mesh=bpy.data.meshes.new(title)
    mesh.from_pydata(vertices,[],faces);mesh.update()
    obj=bpy.data.objects.new(title,mesh);col.objects.link(obj)
    return obj
def studio(sc,col,record,z):
    sc.world.color=(.118,.142,.159)
    # A seamless cyclorama. Floor tangent slightly below the sole.
    profile=[(7.3,-.022)]
    for j in range(1,17):
        a=j*math.pi/32
        profile.append((7.3+3.*sin(a),-.022+3.*(1.-cos(a))))
    profile.append((10.3,12.))
    # Wrap the cove around all five viewpoints. Draw only its inside.
    count=128
    ring=[math.tau*k/count for k in range(count)]
    points=[(radius*cos(a),radius*sin(a),h) for radius,h in profile for a in ring]
    faces=[tuple(range(count))]
    for row in range(len(profile)-1):
        for k in range(count):
            a=row*count+k
            b=row*count+(k+1)%count
            faces.append((a,a+count,b+count,b))
    obj=unit(col,'远山青 · 弧幕',points,faces)
    for p in obj.data.polygons:p.use_smooth=True
    bg=bpy.data.materials.new('雨青')
    bs=socket(bg)
    bs.inputs['Base Color'].default_value=(.135,.181,.192,1)
    bs.inputs['Roughness'].default_value=.92
    t=bg.node_tree
    coat=t.nodes.new('ShaderNodeMixShader')
    geo=t.nodes.new('ShaderNodeNewGeometry')
    transparent=t.nodes.new('ShaderNodeBsdfTransparent')
    coat.location=(441,175)
    geo.location=(-230,700)
    transparent.location=(150,-100)
    out=t.nodes.get('Material Output');out.location=(695,134)
    t.links.new(geo.outputs['Backfacing'],coat.inputs[0])
    t.links.new(bs.outputs[0],coat.inputs[1])
    t.links.new(transparent.outputs[0],coat.inputs[2])
    t.links.new(coat.outputs[0],out.inputs['Surface'])
    obj.data.materials.append(bg)
    origin=(0.,0.,1.18)
    lamp(col,'窗 · 西',(-3.6,-4.9,4.12),610.,(1.,.87,.74),3.27,origin)
    lamp(col,'隔纱',(3.44,-2.8,2.11),364.,(.78,.89,1.),3.8,origin)
    lamp(col,'檐光',(2.17,2.08,3.97),1120.,(.841,.917,1.),2.43,origin)
    lamp(col,'地灯',(-1.12,-3.49,.56),82.,(1.,.64,.371),1.84,origin)
    lamp(col,'漫反射',(-2.,.42,5.),530.,(1.,.979,.87),3.56,(0.,3.,1.))
    # Track just the flight, with a soft lead and settle. Do not reapply
    # that correction to the already waist-relative wall or river takes.
    ground=record['captures'][0]['frames']
    height=np.maximum(z['bones'][:ground,0,2],0.)
    smooth=np.hanning(21)
    altitude=.912*np.convolve(height,smooth/smooth.sum(),'same')
    for tag,degrees in [('正侧',59.),('正面',8.),('侧面',89.),('后侧',143.),('背面',175.)]:
        c=bpy.data.cameras.new(tag)
        c.lens=84.;c.clip_start=.04
        c.sensor_height=23.8
        c.sensor_fit='VERTICAL'
        o=bpy.data.objects.new('机位 · '+tag,c)
        col.objects.link(o)
        angle=radians(degrees)
        o.location=(sin(angle)*9.82,-cos(angle)*9.82,1.18)
        if degrees>90:o.location.z=1.82
        aim(o,(0.,0.,1.003))
        start=o.location.z
        for i in np.flatnonzero(np.convolve(altitude,np.ones(5),'same')>0):
            o.location.z=start+float(altitude[i])
            o.keyframe_insert('location',index=2,frame=int(i))
        if degrees==59:sc.camera=o
    sc.render.resolution_x=1200
    sc.render.resolution_y=1200
    sc.view_settings.exposure=.06
    sc.cycles.max_bounces=3
    sc.cycles.samples=36
    sc.render.film_transparent=False
    sc.sync_mode='FRAME_DROP'
    sc.render.fps=60
def present(sc,record,z):
    sc.frame_start=0
    sc.frame_end=record['rows']-1
    names={'Walk':'缓行','Jog':'小跑','Run':'疾行','Crown':'翻上','Vault':'蹬上矮坎','Ascend':'攀援',
           'Traverse':'横移','Underbeam':'探檐','Soar':'跨跳','Crawl':'破浪','Tread':'踩水','Oarside':'沿舷短游','Springboard':'蹬岸转掌',
           'Float':'入水','Swim':'游水','Rest':'停步','Land':'落地','Bound':'跃起','Sail':'纵身',
           'Wade':'踏浅','Ledge':'托身','Tuck':'收膝','PullUp':'收腰','Wing':'展臂','Hang':'悬垂'}
    labels=z['pose']
    marks=[]
    cuts={c['first']-1:k for k,c in enumerate(record['captures'])}
    cue=np.flatnonzero(z['lights']==2)
    beats={int(cue[0]):'握住灯把',int(cue[-1]+1):'送灯'} if len(cue) else {}
    for i in range(len(labels)):
        if i and labels[i]==labels[i-1] and i not in cuts and i not in beats:continue
        word=names.get(labels[i],labels[i])
        if i in cuts:word=['一 · 行路','二 · 过檐','三 · 渡水','四 · 扶灯'][cuts[i]]
        if i in beats:word=beats[i]
        if i not in cuts and i not in beats and marks and i-marks[-1][0]<42 and labels[i] in ('Walk','Run','Jog','Rest','Tread'):continue
        marks.append((i,word))
        sc.timeline_markers.new(word,frame=i)
    sc['record']=record['archive']
    sc['silk']=record['cloth']
    text=bpy.data.texts.new('阅卷 · 汴水听澜')
    text.write('''汴水听澜　｜　行者衣冠录

空格播放，左右键逐帧，用时间线上的标记跳转。
第一段记录石面上的步态、转向和跳跃，保留了跳跃高度。
第二段是深檐移手与翻顶，第三段是货船旁入水、踩水、疾游、上岸。
第四段是收剑入水、扶住团儿的灯，再将灯放回水流。机位“扶灯”用于检查这段手部动作。
每秒六十帧。镜头固定在人物朝向，行进距离从原记录中扣除。
攀援和游泳段跟随腰部高度。此处无墙和水体，方便观察遮挡处。
斗笠、佩剑的收放与衣摆形态取自同一轮实机记录。
角色的表面采用原有贴图和摄影棚灯光，未套用游戏里的雨水着色。

“行者”包含身形、手掌与五官的形态键。
三片后襟和两条绛带存于“衣摆”的绝对形态键中。
在动作编辑器中选择骨架，可查看五十四条基础动作，含蹬上矮坎、拓印和卷起笺画。
切换到基础动作时请隐藏实机衣摆、斗笠和风灯，单看表演。
完整记录名为 Playback。恢复时可重新打开项目。
六个机位可在大纲视图中切换。选中机位，按 Ctrl 加小键盘 0。

实机时间表
''')
    for frame,label in marks:text.write('%5d    %s\n'%(frame,label))
    text.write('\n动作来源与授权见随附的创作说明。\n')
    sc.frame_set(450)
def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    sc=bpy.context.scene
    sc.name='汴水听澜 · 行者衣冠录'
    workspace(sc)
    record=json.loads((BAKE/'Samples.json').read_bytes())
    assert digest(BAKE/'Seams.npz')==record['cloth']
    z=np.load(BAKE/'Seams.npz',allow_pickle=False)
    people=group('行者',sc.collection)
    rig=library(sc,people,record,z)
    patch=tailoring(people,z)
    lightboat(sc,group('风灯',sc.collection),z)
    sc['pleats']=patch.name
    studio(sc,group('灯光与机位',sc.collection),record,z)
    present(sc,record,z)
    bpy.ops.object.select_all(action='DESELECT')
    rig.select_set(True)
    bpy.context.view_layer.objects.active=rig
    for im in bpy.data.images:
        if im.source=='FILE' and not im.packed_file:im.pack()
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'Windward.blend'),compress=True)
    print('SAVED',len(rig.pose.bones),len(patch.data.shape_keys.key_blocks),flush=True)

def verify(plates):
    path=OUT/'Windward.blend'
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False)
    sc=bpy.context.scene
    z=np.load(BAKE/'Seams.npz',allow_pickle=False)
    record=json.loads((BAKE/'Samples.json').read_bytes())
    assert sc['record']==record['archive'] and sc['silk']==record['cloth']
    assert all(im.packed_file for im in bpy.data.images if im.source=='FILE')
    assert set(json.loads((OUT/'Windward.json').read_bytes())['motions']).issubset(set(bpy.data.actions.keys()))
    assert sc.frame_start==0 and sc.frame_end==record['rows']-1 and sc.render.fps==60
    rig=bpy.data.objects[sc['rig']]
    body=bpy.data.objects[sc['body']]
    pleats=bpy.data.objects[sc['pleats']]
    keys=body.data.shape_keys.key_blocks
    blade=bpy.data.objects[sc['blade']]
    assert len(keys)==20 and len(pleats.data.shape_keys.key_blocks)==record['rows']
    picks=np.unique(np.r_[np.arange(0,record['rows'],41),[row['last']-1 for row in record['captures']],
                           [row['first']-1 for row in record['captures']]])
    poses=z['bones']
    names=z['names']
    cloth=z['xyz']
    visible=z['visible']
    fingers=z['hands']
    v=np.empty((780,3),np.float32)
    align=[];offset=[];flex=[];rod=[]
    lit=z['lights']
    wick=z['wick']
    if np.any(lit):
        obj=bpy.data.objects[sc['lamp']]
        assert digest(ROOT/'SourceAssets/Architecture/SM_PinwheelLamp.glb')==sc['lamp_source']
        picks=np.union1d(picks,np.flatnonzero(lit==2)[::8])
    for i in picks:
        sc.frame_set(int(i))
        if np.any(lit):
            assert bool(lit[i])==(not obj.hide_render)==(not obj.hide_viewport),i
            if lit[i]:
                contact=obj.matrix_world@Vector((-.241,0.,.124))
                rod.append(float(np.linalg.norm(np.array(contact)-wick[i])))
        positions=np.array([tuple(rig.pose.bones[k].head) for k in names])
        align.append(np.linalg.norm(positions-poses[i],axis=1).max())
        fingers_now=np.array([keys[k].value for k in record['keys']])
        flex.append(np.abs(fingers_now-fingers[i]).max())
        assert (not blade.hide_render)==bool(visible[i,2]),i
        src=pleats.evaluated_get(bpy.context.evaluated_depsgraph_get())
        src.data.vertices.foreach_get('co',v.ravel())
        offset.append(np.linalg.norm(v-cloth[i],axis=1).max())
    print('REOPEN',len(picks),'poses, worst mm (bones, pleats), fingers',1000*max(align),1000*max(offset),max(flex),flush=True)
    assert max(align)<.001 and max(offset)<.0003 and max(flex)<.0001
    gate=dict(hash=digest(path),sampled=picks.tolist(),frames=record['rows'],muscles=record['keys'],
              bones_mm=1000*float(max(align)),seam_mm=1000*float(max(offset)),hands=float(max(flex)),
              markers={t.frame:t.name for t in sc.timeline_markers},images=[im.name for im in bpy.data.images if im.packed_file])
    if rod:
        assert max(rod)<.0001
        gate.update(handle_mm=1000*max(rod),lamp_samples=len(rod),held=int(sc['held']))
        print('HANDLE',gate['handle_mm'],'mm at',len(rod),'samples. Pose:',sc['held'],flush=True)
    assert all(gate['markers'][c['first']-1].startswith(n) for c,n in zip(record['captures'],'一二三四'))
    (BAKE/'Reopen.json').write_text(json.dumps(gate,ensure_ascii=False,indent=2),encoding='utf8')
    # Keep the recording identity separate from the unblended GLB library.
    audit=dict(asset=path.name,sha256=gate['hash'],blender=bpy.app.version_string,
               sources=dict(record['sources']),captures=record['captures'],
               fps=record['fps'],frames=record['rows'],reopen=gate)
    if rod:
        audit['sources']['SourceAssets/Architecture/SM_PinwheelLamp.glb']=sc['lamp_source']
    (OUT/'WindwardCapture.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2),encoding='utf8')
    if not plates:return
    sc.cycles.samples=7
    sc.render.resolution_percentage=68
    sc.render.image_settings.file_format='PNG'
    for token in plates.split(','):
        i,sep,cam=token.partition('.')
        cam=cam or '正侧'
        sc.camera=bpy.data.objects['机位 · '+cam]
        if i=='held':i=sc['held']
        sc.frame_set(int(i))
        sc.render.filepath=str(BAKE/('Frame'+token+'.png'))
        bpy.ops.render.render(write_still=True)
if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('--check',action='store_true')
    args.add_argument('--plates',default='')
    opt=args.parse_args(sys.argv[sys.argv.index('--')+1:])
    if not opt.check:build()
    verify(opt.plates)
