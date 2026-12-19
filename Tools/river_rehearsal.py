"""NLA clips, frame-exact changes of viewpoint and project sound on a rehearsal clock."""
from pathlib import Path
from math import tan,radians
import bpy,numpy as np,hashlib
from wing_edit import group,plot,look,world
MUSIC=Path(__file__).resolve().parents[1]/'SourceAssets/Audio/Prepared'

def import_cast(sc,col,entry,path,meta,clip):
    serial=entry['id']
    assert meta['sha256']==hashlib.sha256(path.read_bytes()).hexdigest()
    sc[serial+'GLB']=meta['sha256']
    previous=set(bpy.data.objects);before=set(bpy.data.actions)
    bpy.ops.import_scene.gltf(filepath=str(path),bone_heuristic='BLENDER')
    incoming=[o for o in bpy.data.objects if o not in previous]
    helpers={b.custom_shape for o in incoming if o.type=='ARMATURE' for b in o.pose.bones if b.custom_shape}
    for helper in helpers:helper.hide_render=True
    bodies=[o for o in incoming if o not in helpers and not (o.users_collection and all(c.hide_render for c in o.users_collection))]
    assert len([o for o in bodies if o.type=='MESH'])==1
    for o in bodies:
        for g in list(o.users_collection):g.objects.unlink(o)
        col.objects.link(o)
    rig=next(o for o in bodies if o.type=='ARMATURE')
    assert len(rig.pose.bones)==23
    actions=[a for a in bpy.data.actions if a not in before]
    action=next(a for a in actions if a.name.startswith(clip))
    rig.name=entry['name']+'    /    '+entry['trade']
    sc[serial]=rig.name
    pivot=bpy.data.objects.new('Station    /    '+entry['name'],None)
    pivot.empty_display_type='ARROWS';pivot.empty_display_size=.19
    return rig,pivot,bodies,actions,action

def bind(col,entry,cast,clip,TIMES,phase):
    COUNT=len(TIMES)
    rig,pivot,bodies,actions,action=cast
    pivot.scale=(entry['width'],entry['width'],entry['height'])
    col.objects.link(pivot)
    for o in bodies:
        if not o.parent:o.parent=pivot
    anim=rig.animation_data_create();anim.action=None
    for track in list(anim.nla_tracks):anim.nla_tracks.remove(track)
    layer=anim.nla_tracks.new();layer.name=entry['name']+'    /    '+clip
    n=layer.strips.new(clip,1,action)
    n.use_auto_blend=False
    n.extrapolation='HOLD'
    n.use_animated_time=True
    n.frame_end=COUNT+1
    a,z=action.frame_range
    for i,t in enumerate(TIMES):
        n.strip_time=a+phase(t,z-a)*(z-a)
        n.keyframe_insert(data_path='strip_time',frame=i+1)
    for c in n.fcurves:
        for k in c.keyframe_points:k.interpolation='LINEAR'
    for obj in actions:
        if obj!=action and obj.users<=1:
            obj.use_fake_user=False
    return rig

def cameras(sc,banner,PLATES,TIMES,shot,evaluate):
    views=group(f'{banner}    /    Cuts',sc.collection)
    index=np.array([shot(t) for t in TIMES])
    for j,(_,label,*_) in enumerate(PLATES):
        valid=np.where(index==j)[0]
        start=int(valid[0]+1)
        data=bpy.data.cameras.new(f'{banner}    /    '+label);data.clip_start=.037;data.clip_end=590.
        cam=bpy.data.objects.new(f'{banner}    /    {j+1:02d}    '+label,data)
        cam.rotation_mode='QUATERNION';views.objects.link(cam)
        mark=sc.timeline_markers.new(label,frame=start);mark.camera=cam
        if not j:sc.camera=cam
        eyes=[]
        for i in valid:
            p,q,fov=evaluate(j,TIMES[i])
            eyes.append([*p,*q])
            data.lens=18./tan(radians(fov*.5))
            data.keyframe_insert('lens',frame=int(i+1))
        array=np.array(eyes)
        plot(cam,start,dict(location=world(array[:,:3]),rotation_quaternion=look(array)))

def sound(sc,strips):
    seq=sc.sequence_editor_create()
    sounds=[]
    for i,(key,frame,gain) in enumerate(strips):
        file=MUSIC/(key+'.wav')
        cue=seq.strips.new_sound(key,str(file),channel=i+1,frame_start=frame)
        cue.volume=gain;sc[key]=hashlib.sha256(file.read_bytes()).hexdigest()
        sounds.append((key,cue.sound))
    return sounds
