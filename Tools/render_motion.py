"""Render actual glTF skin deformation at sampled animation times for visual QA."""
import argparse
import io
import json
from pathlib import Path
import numpy as np
import trimesh
from PIL import Image, ImageDraw
from inspect_rig import GLB

def matrix(node):
    if 'matrix' in node: return np.array(node['matrix']).reshape(4,4).T
    q=np.array(node.get('rotation',[0,0,0,1]),dtype=float)
    m=trimesh.transformations.quaternion_matrix(q[[3,0,1,2]])
    m[:3,:3]=m[:3,:3]@np.diag(node.get('scale',[1,1,1]))
    m[:3,3]=node.get('translation',[0,0,0])
    return m

def sample(glb,animation,time):
    nodes=[dict(n) for n in glb.doc['nodes']]
    for channel in animation.get('channels',[]):
        sampler=animation['samplers'][channel['sampler']]
        times=glb.accessor(sampler['input']).ravel()
        values=glb.accessor(sampler['output'])
        i=max(0,min(int(np.searchsorted(times,time,side='right')-1),len(times)-1));j=min(i+1,len(times)-1)
        weight=0 if i==j else np.clip((time-times[i])/(times[j]-times[i]),0,1)
        if sampler.get('interpolation','LINEAR')=='STEP':weight=0
        if sampler.get('interpolation')=='CUBICSPLINE':raise ValueError('Cubic channels need Hermite interpolation; do not silently approximate')
        a,b=values[i].astype(float),values[j].astype(float)
        path=channel['target']['path']
        if path=='rotation':
            # Spherical interpolation uses the shorter quaternion arc.
            dot=float(np.dot(a,b))
            if dot<0:b=-b;dot=-dot
            if dot<.9995:
                angle=np.arccos(np.clip(dot,-1,1))
                value=(np.sin((1-weight)*angle)*a+np.sin(weight*angle)*b)/np.sin(angle)
            else:value=a*(1-weight)+b*weight
            value/=np.linalg.norm(value)
        else:value=a*(1-weight)+b*weight
        nodes[channel['target']['node']][path]=value
    parents={child:index for index,n in enumerate(nodes) for child in n.get('children',[])}
    globals={}
    def world(index):
        if index not in globals:
            globals[index]=(world(parents[index]) if index in parents else np.eye(4))@matrix(nodes[index])
        return globals[index]
    return [world(i) for i in range(len(nodes))]

def scene_at(glb,animation,time):
    doc=glb.doc; worlds=sample(glb,animation,time); scene=trimesh.Scene()
    for index,node in enumerate(doc['nodes']):
        if 'mesh' not in node:continue
        for pi,primitive in enumerate(doc['meshes'][node['mesh']]['primitives']):
            attributes=primitive['attributes']; vertices=glb.accessor(attributes['POSITION'])
            if 'skin' in node:
                skin=doc['skins'][node['skin']]
                inverse=glb.accessor(skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
                transforms=np.array([worlds[j]@ib for j,ib in zip(skin['joints'],inverse)])
                weights=glb.accessor(attributes['WEIGHTS_0']);joints=glb.accessor(attributes['JOINTS_0']).astype(int)
                hom=np.column_stack((vertices,np.ones(len(vertices))))
                moved=np.zeros((len(vertices),4))
                for slot in range(weights.shape[1]):
                    moved+=np.einsum('nij,nj->ni',transforms[joints[:,slot]],hom)*weights[:,slot,None]
                vertices=moved[:,:3]
            else:vertices=trimesh.transform_points(vertices,worlds[index])
            faces=glb.accessor(primitive['indices']).reshape(-1,3)
            mesh=trimesh.Trimesh(vertices=vertices,faces=faces,process=False)
            material=doc.get('materials',[])[primitive.get('material',0)]
            pbr=material.get('pbrMetallicRoughness',{})
            if 'baseColorTexture' in pbr:
                texture=doc['textures'][pbr['baseColorTexture']['index']]
                source=doc['images'][texture['source']]
                view=doc['bufferViews'][source['bufferView']];offset=view.get('byteOffset',0)
                image=Image.open(io.BytesIO(glb.binary[offset:offset+view['byteLength']]))
                uv=glb.accessor(attributes['TEXCOORD_0']);uv[:,1]=1-uv[:,1]
                mesh.visual=trimesh.visual.TextureVisuals(uv=uv,image=image)
            scene.add_geometry(mesh,node_name=f'{index}_{pi}')
    return scene

def render(scene,path,bounds):
    center=np.mean(bounds,axis=0);distance=float(np.max(bounds[1]-bounds[0]))*1.8
    eye=center+np.array([distance*.94,distance*.12,distance*.34])
    forward=eye-center;forward/=np.linalg.norm(forward)
    right=np.cross([0,1,0],forward);right/=np.linalg.norm(right)
    up=np.cross(forward,right)
    transform=np.eye(4);transform[:3,0]=right;transform[:3,1]=up;transform[:3,2]=forward;transform[:3,3]=eye
    scene.camera_transform=transform
    path.write_bytes(scene.save_image(resolution=(540,700),visible=True,background=[28,33,42,255]))

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path);parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--clip',help='Render only this named clip')
    args=parser.parse_args();args.output.mkdir(parents=True,exist_ok=True)
    glb=GLB(args.source);baseline=scene_at(glb,{},0).bounds
    report=[]; panels=[]
    for ai,animation in enumerate(glb.doc.get('animations',[])):
        duration=float(max(glb.accessor(s['input']).max() for s in animation['samplers']))
        name=animation.get('name',str(ai));frames=[]
        if args.clip and args.clip!=name:continue
        scenes=[scene_at(glb,animation,duration*f) for f in (.10,.35,.65,.90)]
        camera_bounds=np.array([np.min([s.bounds[0] for s in scenes],axis=0),np.max([s.bounds[1] for s in scenes],axis=0)])
        for fi,fraction in enumerate((.10,.35,.65,.90)):
            path=args.output/f'clip_{ai}_{fi}.png'
            scene=scenes[fi];render(scene,path,camera_bounds)
            frame=Image.open(path).convert('RGB');ImageDraw.Draw(frame).text((12,12),f'{name} / {duration*fraction:.2f}s',fill='white')
            frames.append(frame)
        strip=Image.new('RGB',(540*4,700),(28,33,42))
        for fi,frame in enumerate(frames):strip.paste(frame,(fi*540,0))
        strip.save(args.output/f'clip_{ai}_strip.jpg',quality=92)
        report.append({'name':name,'duration':duration,'strip':f'clip_{ai}_strip.jpg'})
    (args.output/('clips_'+args.clip+'.json' if args.clip else 'clips.json')).write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps(report,indent=2))
