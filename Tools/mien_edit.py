"""Six Voices. Reopenable facial animation and sound study in Blender."""
import bpy,sys,json,hashlib,math
from math import sin,cos,radians
from mathutils import Vector as V
import numpy as np
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
STAGE=ROOT/'QA/Mien/Stage'
DISTRIBUTION=ROOT/'Distribution/Workshop'
PANELS=ROOT/'QA/Mien/Plates'
sys.path.insert(0,str(Path(__file__).resolve().parent))
from wing_edit import group
from river_rehearsal import import_cast,sound
def digest(path):
    h=hashlib.sha256()
    with path.open('rb') as r:
        for block in iter(lambda:r.read(1<<20),b''):h.update(block)
    return h.hexdigest()
def pigment(body,name):
    m=body.active_material
    m.name='Costume    /    '+name
    tree=m.node_tree
    surface=tree.nodes['Principled BSDF']
    base=surface.inputs['Base Color']
    colour=base.links[0].from_socket
    tree.links.remove(base.links[0])
    def make(t,x,y,label):
        u=tree.nodes.new('ShaderNode'+t)
        u.label=label;u.location=(x,y)
        return u
    def plug(o,v):
        if isinstance(o,bpy.types.NodeSocket):tree.links.new(o,v)
        else:v.default_value=o
    def coords(index,y):
        key=make('UVMap',-1570,y,'Bind coordinates '+str(index))
        key.uv_map=body.data.uv_layers[index].name
        return key.outputs[0]
    def operation(math,x,y,s,a,b):
        key=make('Math',x,y,s);key.operation=math
        plug(a,key.inputs[0]);plug(b,key.inputs[1]);key.use_clamp=True
        return key.outputs[0]
    def sample(x,y,label,st,a,b):
        matrix=make('VectorMath',x,y,label+' scale')
        matrix.operation='MULTIPLY_ADD'
        plug(st,matrix.inputs[0]);plug(a,matrix.inputs[1]);plug(b,matrix.inputs[2])
        image=make('TexImage',x+224,y,label+' layer')
        image.image=bpy.data.images.load(str(STAGE/(label+'.png')),check_existing=True)
        image.image.alpha_mode='STRAIGHT'
        image.extension='EXTEND'
        plug(matrix.outputs[0],image.inputs[0])
        return image.outputs[0],image.outputs[1]
    def layer(x,y,s,weight,a,b):
        mix=make('MixRGB',x,y,s)
        plug(weight,mix.inputs[0]);plug(a,mix.inputs[1]);plug(b,mix.inputs[2])
        return mix.outputs[0]
    zone=coords(1,-864)
    split=make('SeparateXYZ',-1330,-902,'Skin or enamel')
    plug(zone,split.inputs[0])
    skin=operation('MULTIPLY',-1010,-898,'Facial weight',split.outputs[0],-1.)
    arch=operation('GREATER_THAN',-738,-913,'Inlay',split.outputs[0],1.5)
    mask,opacity=sample(-1352,-1218,name,coords(2,-1218),(256/288.,256/360.,1.),(.5,.5-256/360.,0.))
    water,_=sample(-1352,-1582,'Arch',zone,(.125,1.,1.),(0,0,0))
    opacity=operation('MULTIPLY',-699,-1215,'Eyelids',skin,opacity)
    face=layer(-468,-1186,'Iris and waterline',opacity,colour,mask)
    skin_and_mouth=layer(-215,-1130,'Inner mouth',arch,face,water)
    plug(skin_and_mouth,base)
    # The inner shell is only a few millimetres behind the lip. Keep a
    # warm indirect contribution when the cavity falls into full shadow.
    fill=operation('MULTIPLY',-367,-1658,'Mouth bounce',arch,.139)
    plug(water,surface.inputs['Emission Color'])
    plug(fill,surface.inputs['Emission Strength'])
    # Glints on the captured silk travel like polished metal when the
    # converted metallic channel is near one. Preserve buckle contrast
    # and give the full robe a minimum broad, diffuse highlight.
    for i,(param,op,value) in enumerate((('Metallic','MULTIPLY',.17),('Roughness','MAXIMUM',.521))):
        socket=surface.inputs[param]
        original=socket.links[0].from_socket if socket.is_linked else socket.default_value
        if socket.is_linked:tree.links.remove(socket.links[0])
        plug(operation(op,-63,-1770-192*i,'Woven cloth '+param,original,value),socket)
    tree.nodes.active=colour.node
    for node in tree.nodes:
        if node.type=='NORMAL_MAP':node.inputs['Strength'].default_value=.31
    surface.inputs['Specular IOR Level'].default_value=.337
    surface.inputs['Subsurface Weight'].default_value=.036
    surface.inputs['Subsurface Scale'].default_value=.0026
def keys(body,shot,curves):
    data=body.data.shape_keys
    values=np.asarray(shot['tracks'],dtype=float)/255.
    assert len(values)==shot['span'] and len(data.key_blocks) in (6,10)
    if len(data.key_blocks)==10:
        source=json.loads((ROOT/'Content/River/Data/Likeness.json').read_text())
        role=next(r for r in source['actors'] if r['id']==shot['entry']['id'])
        assert role['skin']==shot['entry']['skin']
        for k,w in zip(source['fields'],role['profile']):
            data.key_blocks[k].slider_min=-1.
            data.key_blocks[k].value=w
    data.name='Mien    /    '+shot['key']
    data.animation_data_clear()
    start=shot['start']
    for j,name in enumerate(curves):
        v=data.key_blocks[name]
        v.value=values[0,j]
        v.keyframe_insert('value',frame=start,group='Speech' if name!='Blink' else 'Eyes')
        a=data.animation_data.action
        a.name='Inflection    /    '+shot['key']
        path=v.path_from_id('value')
        fc=a.fcurves.find(path)
        fc.keyframe_points.add(len(values)-1)
        xy=np.stack([np.arange(start,start+len(values)),values[:,j]],axis=-1)
        fc.keyframe_points.foreach_set('co',xy.astype('f').ravel())
        for k in fc.keyframe_points:k.interpolation='LINEAR'
        fc.update()
    assert len(a.fcurves)==5
    data['Dialogue']=shot['caption']
    data['Track SHA256']=shot['voice']
    for i,k in enumerate(shot['peaks']):
        a.pose_markers.new(str(i+1).zfill(2)+'    '+k['sound'].capitalize()).frame=shot['at']+round(k['at']*60)
    return a
def animate(sc,col,shot,cast,dx):
    rig,pivot,bodies,actions,act=cast
    entry=shot['entry']
    pivot.location.x=dx
    pivot.scale=entry['width'],entry['width'],entry['height']
    col.objects.link(pivot)
    for o in bodies:
        if not o.parent:o.parent=pivot
    body=next(o for o in bodies if o.type=='MESH')
    body.name='Reading    /    '+shot['key']
    rig.show_in_front=False
    rig.display_type='WIRE'
    rig.hide_render=True
    anim=rig.animation_data_create()
    anim.action=None
    for layer in list(anim.nla_tracks):anim.nla_tracks.remove(layer)
    for a in actions:
        if a!=act:bpy.data.actions.remove(a)
    act.name='Gesture    /    '+shot['key']
    a=anim.nla_tracks.new()
    a.name=shot['key']+'    /    gesture'
    start=shot['start'];span=shot['span']
    strip=a.strips.new('Reading',start,act)
    strip.use_auto_blend=False;strip.extrapolation='HOLD'
    strip.scale=span/(act.frame_range[1]-act.frame_range[0])
    return rig,body
def aim(obj,goal):
    obj.rotation_euler=(V(goal)-obj.location).to_track_quat('-Z','Y').to_euler()
def lamp(col,name,at,level,rgb,size,goal):
    data=bpy.data.lights.new(name,'AREA')
    data.energy=level;data.color=rgb
    data.shape='DISK';data.size=size
    o=bpy.data.objects.new(name,data)
    col.objects.link(o);o.location=at
    aim(o,goal)
    return o

def recording(sc,col,shot,rig,body,index):
    entry=shot['entry']
    start=shot['start'];count=shot['span']
    cfg=json.loads((ROOT/'SourceAssets/Characters'/entry['skin']/'Prepared/Mien/measurements.json').read_text())['landmarks']
    # Resolve the actual nose position in the undeformed fitting chart.
    mesh=body.data
    mask=np.zeros(len(mesh.loops)*2,dtype='f');q=mask.copy()
    mesh.uv_layers[1].data.foreach_get('uv',mask)
    mesh.uv_layers[2].data.foreach_get('uv',q)
    u,v=q.reshape(-1,2).T
    u=u*256.+162.
    v=(1.-v)*256.+180.
    target=cfg['mouth'][1]*.46+.27*(cfg['left'][1]+cfg['right'][1])
    x=cfg['mouth'][0]
    what=np.flatnonzero((mask[::2]<-.32)&(abs(u-x)<15)&(abs(v-target)<15))
    assert len(what)>5,(entry['skin'],len(what))
    idx=np.unique([mesh.loops[k].vertex_index for k in what])
    p=np.mean([mesh.vertices[k].co[:] for k in idx],axis=0)
    centre=rig.data.bones['Head'].matrix_local.inverted()@V(p)
    samples=np.unique(np.r_[np.arange(start,start+count,8),start+count-1])
    face=[]
    hair=[]
    local=np.empty(len(mesh.vertices)*3,dtype=np.float32)
    mesh.vertices.foreach_get('co',local)
    local=local.reshape(-1,3)
    local=local[local[:,2]>local[:,2].max()-.127]
    local=np.c_[local,np.ones(len(local))]
    rest=rig.data.bones['Head'].matrix_local.inverted()
    for frame in samples:
        sc.frame_set(int(frame))
        at=rig.matrix_world@rig.pose.bones['Head'].matrix@centre
        face.append(at[:])
        world=np.asarray(rig.matrix_world@rig.pose.bones['Head'].matrix@rest)
        hair.append((local@world.T)[:,:3])
    face=np.asarray(face)
    print('BIAN performance',entry['skin'],face.mean(axis=0).round(4),np.ptp(face,axis=0).round(4),flush=True)
    mean=V(face.mean(axis=0))
    camera=bpy.data.cameras.new('Rehearsal lens    /    '+entry['name'])
    camera.lens=51.7
    camera.sensor_width=36.
    camera.clip_start=.03
    o=bpy.data.objects.new('Voice    /    '+entry['name'],camera)
    col.objects.link(o)
    a=radians([4.3,-12.1,8.1,-5.,11.,-7.3][index%6])
    sign=1. if a>0 else -1.
    records=[]
    for k,f in enumerate(samples):
        goal=mean.lerp(V(face[max(k-2,0):k+3].mean(axis=0)),.74)
        goal+=V((.016*sign,0,-.011))
        o.location=mean+V((sin(a)*1.16,-cos(a)*1.16,.037))+.51*(goal-mean)
        aim(o,goal)
        records.append((o.location.copy(),o.rotation_euler.copy()))
    # Fit the projected crown all the way through the shoulder gesture.
    margin=.071
    rise=0.
    for (loc,angles),crown in zip(records,hair):
        local=(crown-np.array(loc))@np.asarray(angles.to_matrix())
        depth=-local[:,2]
        need=local[:,1]-(.5-margin)*(36./camera.lens)*(9./16.)*depth
        rise=max(rise,float(np.max(need)))
    heights=[]
    for k,(loc,angles) in enumerate(records):
        f=samples[k]
        o.rotation_euler=angles
        o.location=loc+V((0.,0.,rise))
        local=(hair[k]-np.array(o.location))@np.asarray(angles.to_matrix())
        heights.append(float(np.max(.5+local[:,1]/(-local[:,2])*(camera.lens/36.)*(16./9.))))
        for prop in ('location','rotation_euler'):o.keyframe_insert(data_path=prop,frame=int(f))
    assert max(heights)<.95,(entry['name'],max(heights))
    o['Minimum crown clearance']=1.-max(heights)
    print('BIAN headroom',entry['name'],round(rise,4),round(1.-max(heights),4),flush=True)
    o.animation_data.action.name='Reading lens    /    '+shot['key']
    sc.timeline_markers.new(entry['name']+'    /    '+entry['trade'],frame=start).camera=o
    sc.timeline_markers.new(shot['key']+'     '+shot['caption'],frame=shot['at'])
    if index==0:sc.camera=o
    key=lamp(col,'Window    /    '+shot['key'],mean+V((-.53,-.71,.68)),19.4,(1.,.849,.766),.96,mean)
    lamp(col,'Canal    /    '+shot['key'],mean+V((.57,-.45,.19)),6.92,(.583,.791,1.),1.23,mean)
    lamp(col,'Lantern    /    '+shot['key'],mean+V((.47,.63,.75)),33.,(1.,.571,.284),.65,mean)
    return list(mean)
def notes(reel):
    text=bpy.data.texts.new('阅卷 · 街巷乡音')
    text.write("""汴水听澜　｜　街巷乡音

按空格试听。时间线标记标出每位街坊登场和开口的时刻。
每秒六十帧，录音已保存在序列编辑器里。

选中人物网格，在物体数据属性里查看形态键。
在动作编辑器里打开对应的 Inflection 动作。
重音标记按拼音估计，嘴形分为开合、撮起和横展，另有眉梢与眨眼。
四个形貌参数控制颌、颧、鼻与额。

发音时的口形取自实机数据。摆臂为排练示范，眼神平视。
游戏中另有注视、走动、天气、衣料与灯光。
修改本文件不会自动写回游戏。手动修改后请另存。

""")
    for sh in reel['shots']:
        text.write('%04d    %s    %s\n'%(sh['at'],sh['entry']['name'],sh['caption']))
    text.write('\n语音表校验值    '+reel['source'])
def workspace(sc):
    sc.world=bpy.data.worlds.new('Rainy afternoon')
    sc.world.color=(.026,.037,.047)
    sc.render.resolution_x=1280
    sc.render.resolution_y=720
    sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGB'
    sc.render.fps=60;sc.render.fps_base=1.
    sc.render.engine='CYCLES'
    sc.cycles.device='CPU';sc.cycles.samples=24
    sc.cycles.use_denoising=True
    sc.cycles.max_bounces=3
    sc.sync_mode='AUDIO_SYNC'
    sc.render.use_sequencer=False
    sc.view_settings.view_transform='AgX'
    for win in bpy.data.screens:
        for area in win.areas:
            if area.type!='VIEW_3D':continue
            s=area.spaces.active
            s.overlay.show_overlays=False
            s.shading.color_type='TEXTURE'
            s.shading.type='MATERIAL'
            s.shading.use_scene_lights=True
            s.shading.use_scene_world=True
            s.clip_start=.018
            s.region_3d.view_perspective='CAMERA'
            s.region_3d.view_camera_zoom=12.
def build(name,pilot=False):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    sc.name='汴水听澜 · 街巷乡音' if name=='KinVoices' else '汴水听澜 · 水上乡音'
    workspace(sc)
    reel=json.loads((STAGE/'Read.json').read_text(encoding='utf8'))
    if pilot:reel['shots']=reel['shots'][:1]
    sc.frame_start=1
    sc.frame_end=sum(sh['span'] for sh in reel['shots'])
    sc['Source']=reel['source']
    sc['Title']=name
    notes(reel)
    starts=[]
    for i,sh in enumerate(reel['shots']):
        entry=sh['entry']
        skin=entry['skin']
        col=group('Reader    /    '+entry['name'],sc.collection)
        use='Call' if sh['key']=='B221' else 'Talk'
        alias=sh.get('alias',skin)
        meta={'sha256':reel['actors'][alias]['compiled']}
        cast=import_cast(sc,col,entry,STAGE/(alias+'.glb'),meta,use)
        rig,body=animate(sc,col,sh,cast,4.23*i)
        body['SkinSource']=meta['sha256']
        pigment(body,skin)
        keys(body,sh,reel['curves'])
        recording(sc,col,sh,rig,body,i)
        starts.append(('VO_'+sh['key'],sh['at'],1.))
    strips=sound(sc,starts)
    for label,s in strips:
        if not s.packed_file:
            pack=getattr(s,'pack',None)
            if pack:pack()
    for image in bpy.data.images:
        if image.source=='FILE' and not image.packed_file:image.pack()
    if not all(s.packed_file for _,s in strips):
        bpy.ops.file.pack_all()
    assert all(s.packed_file for _,s in strips)
    entry=reel['shots'][0]
    focus=entry['at']+round(entry['peaks'][2]['at']*60)
    sc.frame_set(focus)
    bpy.ops.object.select_all(action='DESELECT')
    ob=bpy.data.objects['Reading    /    '+entry['key']]
    bpy.context.view_layer.objects.active=ob
    ob.select_set(True)
    for win in bpy.data.screens:
        for area in win.areas:
            if area.type=='VIEW_3D':area.spaces.active.camera=sc.camera
    bpy.context.preferences.filepaths.save_version=0
    path=(STAGE if (pilot or '--trial' in sys.argv) else DISTRIBUTION)/(name+'.blend')
    bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True)
    return path

def readback(path,pilot,plates):
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False)
    sc=bpy.context.scene
    reel=json.loads((STAGE/'Read.json').read_text(encoding='utf8'))
    shots=reel['shots'][:1] if pilot else reel['shots']
    assert sc.frame_end==sum(s['span'] for s in shots) and sc.render.fps==60
    assert len(sc.sequence_editor.strips)==len(shots)
    assert all(image.packed_file for image in bpy.data.images if image.source=='FILE')
    assert sc['Source']==reel['source']
    hits=0;err=0.
    details=[]
    PANELS.mkdir(exist_ok=True,parents=True)
    for sh in shots:
        cue='VO_'+sh['key']
        strip=next(s for s in sc.sequence_editor.strips if s.name==cue)
        assert strip.sound.packed_file and strip.frame_start==sh['at']
        assert hashlib.sha256(strip.sound.packed_file.data).hexdigest()==sh['voice']
        body=bpy.data.objects['Reading    /    '+sh['key']]
        alias=sh.get('alias',sh['entry']['skin'])
        wanted=reel['actors'][alias]['compiled']
        if 'SkinSource' in body or path.stem=='KinVoices':
            assert body.get('SkinSource','')==wanted,('Retired mesh',sh['key'],alias)
        keys=body.data.shape_keys
        span=sh['span']
        assert len(keys.animation_data.action.fcurves)==5
        frames=np.arange(span)+sh['start']
        for j,name in enumerate(reel['curves']):
            key=keys.key_blocks[name]
            fc=keys.animation_data.action.fcurves.find(key.path_from_id('value'))
            assert len(fc.keyframe_points)==span
            got=np.array([fc.evaluate(int(f)) for f in frames])
            err=max(err,float(np.max(np.abs(got-np.asarray(sh['tracks'])[:,j]/255.))))
        for i in range(0,span,9):
            sc.frame_set(int(frames[i]))
            assert sc.camera.name=='Voice    /    '+sh['entry']['name'],(sc.camera.name,sh['entry']['name'])
            for j,name in enumerate(reel['curves']):
                err=max(err,abs(float(keys.key_blocks[name].value)-sh['tracks'][i][j]/255.))
            hits+=1
        salient=sh['start']+int(np.argmax(np.array(sh['tracks'])[:,0]))
        details.append(dict(cue=cue,name=sh['entry']['name'],start=sh['start'],speech=sh['at'],frames=span,
                            n=len(sh['peaks']),pose=salient,sha256=sh['voice'],
                            headroom=sc.camera['Minimum crown clearance']))
    assert err<.00002,err
    result=dict(name=sc.name,frames=sc.frame_end,playback_hz=sc.render.fps,cues=details,
                poses_checked=hits,key_values=sc.frame_end*5,curve_max=err,source=sc['Source'],
                packed_sounds=len(sc.sequence_editor.strips),sha256=digest(path),
                fitted_models={s['key']:bpy.data.objects['Reading    /    '+s['key']].get('SkinSource','') for s in shots})
    path.with_suffix('.json').write_text(json.dumps(result,indent=2))
    print('BIAN rehearsal verified',hits,err,len(shots),'audio',flush=True)
    if plates:
        PANELS.mkdir(parents=True,exist_ok=True)
        wav_path=PANELS/(path.stem+'.wav')
        bpy.ops.sound.mixdown(filepath=str(wav_path),container='WAV',codec='PCM',format='S16',channels='STEREO')
        assert wav_path.stat().st_size>10000
        sc.render.resolution_percentage=60
        sc.cycles.samples=8
        sc.render.use_file_extension=True
        for i,(sh,info) in enumerate(zip(shots,details)):
            if '--sample' in sys.argv and i+1 not in (1,2,4,7,9,11,15,16):continue
            sc.frame_set(info['pose'])
            sc.render.filepath=str(PANELS/(path.stem+'_'+str(i+1).zfill(2)+'.png'))
            bpy.ops.render.render(write_still=True)
            print('BIAN plate',sc.frame_current,sc.camera.name,flush=True)
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    if '--stage' in args:
        label=args[args.index('--stage')+1]
        assert label.isalnum()
        STAGE=STAGE.parent/label
    pilot='--pilot' in args
    name=args[0]
    path=(STAGE if (pilot or '--trial' in sys.argv) else DISTRIBUTION)/(name+'.blend')
    if '--verify' not in args:
        if path.exists() and not pilot:raise ValueError('Use a new study name to preserve previous edits')
        build(name,pilot)
    readback(path,pilot,'--plates' in args)
