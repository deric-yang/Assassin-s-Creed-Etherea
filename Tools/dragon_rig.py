"""Bring evaluated in-engine joints back as editable Blender transform channels."""
from mathutils import Vector as V,Quaternion
from pathlib import Path
from collections import defaultdict
import bpy,csv,math,hashlib

NAME='The Dragon Gate'
FPS=30
SAMPLES=901
PATH=Path(__file__).resolve().parents[1]/'SourceAssets/Architecture/DragonGate.csv'
def read():
    tracks=defaultdict(list)
    with PATH.open(encoding='utf-8') as src:
        for j,row in enumerate(csv.DictReader(src)):
            idx=int(row['slot'])
            k=int(row['frame'])
            assert k==len(tracks[idx])+1
            active=int(row['show'])
            x,y,z=[float(row[s]) for s in ('x','y','z')]
            a,b,c,d=[float(row['q'+s]) for s in 'xyzw']
            # Reflect Y in local and world space. A quaternion is an axial vector.
            q=Quaternion((d,-a,b,-c)).normalized()
            s=V([float(row['s'+k]) for k in 'xyz'])
            if tracks[idx] and q.dot(tracks[idx][-1][4])<0:q.negate()
            assert row['mesh'].startswith('SM_')
            tracks[idx].append((k,row['mesh'][3:],active,V((x,-y,z)),q,s))
    assert len(tracks)==35
    assert all(len(line)==SAMPLES for line in tracks.values())
    return tracks
def compose(city,parts,collect):
    tracks=read()
    sc=bpy.data.scenes.new(NAME)
    sc.render.fps=FPS
    sc.frame_start=1;sc.frame_end=SAMPLES-1
    sc.render.resolution_x=1920;sc.render.resolution_y=1080;sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG';sc.render.filepath='//Review/DragonGate'
    sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=12;sc.cycles.use_denoising=True
    sc.cycles.max_bounces=3
    sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
    sc.view_settings.exposure=.356
    sc.world=city.world
    sc.unit_settings.system='METRIC'
    sc['attribution']='Acting rigs authored in RiverShadows, sampled in-engine and mirrored back to Blender.'
    sc['timing']='Thirty seconds at 30 fps. Visibility cuts separate the entries under the painted waves.'
    sc['source_sha256']=hashlib.sha256(PATH.read_bytes()).hexdigest()
    for leaf in ['ShadowStand','PaperMountains','PaperBreakers','PearCloud']:
        obj=city.objects.get(leaf)
        assert obj is not None,leaf
        sc.collection.objects.link(obj)
    rig=bpy.data.collections.new('Articulated cutouts')
    sc.collection.children.link(rig)
    count=0
    for idx,keys in sorted(tracks.items()):
        mesh=keys[0][1]
        o=bpy.data.objects.new('Cut %02d   '%idx+mesh,parts[mesh].data)
        rig.objects.link(o)
        o['slot']=idx
        o.rotation_mode='QUATERNION'
        last=None
        for j,(k,key,on,xyz,q,s) in enumerate(keys):
            assert mesh==key
            if on!=last:
                o.hide_render=o.hide_viewport=not on
                for prop in ('hide_render','hide_viewport'):o.keyframe_insert(data_path=prop,frame=k)
            if on or last or k==1:
                o.location=xyz;o.rotation_quaternion=q;o.scale=s
                for channel in ['location','rotation_quaternion','scale']:o.keyframe_insert(data_path=channel,frame=k)
            last=on
        # The linked city uses a held illustration at the end of the turn.
        _,_,present,xyz,q,s=keys[round(22.21*FPS)]
        if present:
            static=bpy.data.objects.new('The crossing   '+mesh,o.data)
            static.rotation_mode='QUATERNION'
            static.location=xyz;static.rotation_quaternion=q;static.scale=s
            collect('Peony Shed/The South Walk/The crossing').objects.link(static)
            count+=1
    # Separate editing camera. The street has its own six extra views.
    camera=bpy.data.cameras.new('Shadow stage')
    c=bpy.data.objects.new('Proscenium',camera);sc.collection.objects.link(c)
    c.location=(35.478,46.287,2.387)
    c.rotation_euler=(V((35.478,41.219,2.316))-c.location).to_track_quat('-Z','Y').to_euler()
    c.data.lens=27.5;c.data.clip_end=340;c.data.clip_start=.015
    sc.camera=c
    for nm,p,lumens in [('West lamp',(31.919,41.933,2.915),54.),('East lamp',(39.037,41.933,2.915),54.)]:
        lamp=bpy.data.lights.new(nm,'POINT');lamp.energy=lumens;lamp.shadow_soft_size=.31;lamp.color=(1.,.451,.204)
        lo=bpy.data.objects.new(nm,lamp);lo.location=p;sc.collection.objects.link(lo)
    for t,title in [(0,'Wooden clappers'),(3.08,'First leap'),(8.183,'Second leap'),(12.936,'Third leap'),
                    (14.39,'The ridge'),(16.725,'A change of shape'),(19.31,'Tail of fire'),(22.451,'The pearl'),(25.256,'Dive'),(27.1,'Coda')]:
        sc.timeline_markers.new(title,frame=1+round(t*FPS))
    sc.frame_set(1+round(22.21*FPS))
    return count

def verify():
    scene=bpy.data.scenes[NAME]
    current=bpy.context.window.scene
    bpy.context.window.scene=scene
    tracks=read()
    assert scene['source_sha256']==hashlib.sha256(PATH.read_bytes()).hexdigest()
    parts={o['slot']:o for o in scene.objects if 'slot' in o}
    assert len(parts)==len(tracks)
    positions=0;hidden=0
    worst=0.
    for k in (1,21,114,271,333,432,477,528,579,614,650,674,738,806,888):
        scene.frame_set(k)
        graph=bpy.context.evaluated_depsgraph_get()
        for i,src in parts.items():
            o=src.evaluated_get(graph)
            _,key,vis,xyz,q,scale=tracks[i][k-1]
            assert bool(o.hide_render)!=bool(vis) and bool(o.hide_viewport)!=bool(vis),(k,i,vis)
            if vis:
                positions+=1
                err=max((o.location-xyz).length,1.-abs(o.rotation_quaternion.dot(q)),(o.scale-scale).length)
                assert err<.00003,(key,k,err)
                worst=max(worst,err)
            else:hidden+=1
    scene.frame_set(1+round(22.21*FPS))
    bpy.context.window.scene=current
    return dict(rig=scene.name,fps=FPS,frames=SAMPLES-1,keyTracks=len(parts),visibleChecks=positions,hiddenChecks=hidden,maxTransformDelta=worst,source=scene['source_sha256'])
