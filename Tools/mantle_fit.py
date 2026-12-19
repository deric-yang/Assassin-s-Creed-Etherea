"""Measure the courier's rig in actor space. These measurements and binding
are only for this project's own Tripo courier in the native engine reference pose.
"""
from pathlib import Path
import numpy as np
import json,sys,hashlib
from weave_motion import GLB,ROOT,serialize,copy
from render_motion import sample

SRC=ROOT/'SourceAssets/Characters/FerryRunner/Prepared/r01/FerryRunner.glb'
DEST=SRC.parents[2]/'Mantle'
DEST.mkdir(exist_ok=True,parents=True)

def geometry():
    f=GLB(SRC)
    ns=f.doc['nodes']
    bind=np.stack(sample(f,{},0))
    j=f.doc['skins'][0]['joints']
    refs={ns[i]['name']:bind[i,:3,3][[2,0,1]]*[1,-1,1] for i in j}
    a=f.doc['meshes'][0]['primitives'][0]['attributes']
    p=f.accessor(a['POSITION'])[:,[2,0,1]]*[1,-1,1]
    return f,p,refs

def sizes():
    f,v,refs=geometry()
    data={k:v.tolist() for k,v in refs.items()}
    def box(p):
        low,high=np.percentile(p,[2.5,97.5],axis=0)
        return dict(c=np.round(.5*(high+low),5).tolist(),r=np.round(.5*(high-low),5).tolist())
    limbs={}
    for key,toward in [('lowerarm','hand'),('upperarm','lowerarm'),('calf','foot')]:
        for h in ['_l','_r']:
            a=refs[key+h]
            b=refs[toward+h]
            limb=key+h
            axis=1 if key!='calf' else 2
            offsets=np.linspace(.077,.934,12)
            measurements=[]
            for t in offsets:
                u=a+(b-a)*t
                d=v-u
                good=(np.abs(d[:,axis])<.018)&(np.linalg.norm(d,axis=1)<(.157 if key!='calf' else .129))
                assert sum(good)>0,(limb,t)
                measurements.append(dict(t=round(float(t),4),**box(v[good])))
            limbs[limb]=measurements
    measures=dict(sha256=hashlib.sha256(SRC.read_bytes()).hexdigest(),joints=data,limbs=limbs)
    (DEST/'pattern.json').write_text(json.dumps(measures,indent=1))
    for key,rows in limbs.items():
        print(key,' '.join(str(np.round(np.array(row['r'])*100,1).tolist()) for row in rows[1::5]))
    return measures

def bind(x,f):
    indices={f.doc['nodes'][node]['name']:i for i,node in enumerate(f.doc['skins'][0]['joints'])}
    # Interpolate along the moving edge. Keeping bindings in actor space also
    # keeps seam weights identical across hard edges, UV seams and materials.
    joints=np.zeros((len(x['pos']),4),np.uint16)
    weights=np.zeros(joints.shape,np.float32)
    def sm(t):
        t=np.clip(t,0,1)
        return t*t*(3-2*t)
    for group,name in enumerate(x['names']):
        sel=np.flatnonzero(x['groups']==group)
        a,b,c=x['pos'][sel].T
        def add(j,w,k=0):
            joints[sel,k]=indices[j]
            weights[sel,k]=w
        if name=='clasp':
            d=sm((abs(b)-.108)/.192)*.68
            add('spine_03',1-d)
            add('clavicle_l',d*(b>=0),1)
            add('clavicle_r',d*(b<0),2)
        elif name=='register':
            add('spine_03',1.)
        elif name=='doublet':
            lo=sm((c-.984)/.17)
            hi=sm((c-1.15)/.16)
            add('spine_01',1.-lo)
            add('spine_02',lo-hi,1)
            add('spine_03',hi,2)
        elif name=='sash':
            d=.42*sm((c-.918)/.17)
            add('pelvis',1.-d)
            add('spine_01',d,1)
        elif name.startswith('skirt'):
            d=sm((.929-c)/.263)
            add('pelvis',1.-d)
            add('thigh_'+name[-1],d,1)
        else:
            add(str(name),1.)
    i=np.argsort(-weights,axis=1)
    assert np.allclose(weights.sum(axis=1),1.)
    assert np.all(weights>=0)
    return np.take_along_axis(joints,i,axis=1),np.take_along_axis(weights,i,axis=1)

def build(x,f,j,w,full=False,package="NightPost",directory=None):
    if full:
        doc=copy.deepcopy(f.doc)
        blob=bytearray(f.binary)
    else:
        doc={k:copy.deepcopy(f.doc[k]) for k in ['nodes','skins','scenes','scene']}
        doc.update(asset={'generator':'Bianjing / Night Post','version':'2.0'},accessors=[],bufferViews=[],meshes=[],materials=[],buffers=[{}])
        blob=bytearray()
    def put(arr,ty,component=5126,bounds=False):
        dtype={5126:'<f4',5125:'<u4',5123:'<u2'}[component]
        a=np.ascontiguousarray(arr,dtype=dtype)
        assert np.isfinite(a).all()
        blob.extend(b'\0'*((-len(blob))%4))
        rec=dict(bufferView=len(doc['bufferViews']),componentType=component,count=len(a),type=ty)
        if bounds:
            rec.update(min=a.min(axis=0).tolist(),max=a.max(axis=0).tolist())
        doc['bufferViews'].append(dict(buffer=0,byteOffset=len(blob),byteLength=a.nbytes))
        blob.extend(a.tobytes())
        doc['accessors'].append(rec)
        return len(doc['accessors'])-1
    if not full:
        sk=doc['skins'][0]
        sk['inverseBindMatrices']=put(f.accessor(sk['inverseBindMatrices']).reshape(-1,16),'MAT4')
        doc['nodes'][23]['name']=package
    else:
        doc['nodes'][24]['children'].append(len(doc['nodes']))
        doc['nodes'].append(dict(mesh=len(doc['meshes']),skin=0,name='NightPost'))
    mesh=dict(name=package,primitives=[])
    doc['meshes'].append(mesh)
    pos=x['pos'][:,[1,2,0]]
    norm=x['normal'][:,[1,2,0]]
    tc=x['uv'].copy()
    tc[:,1]=1-tc[:,1]
    mi=x['mat']
    triangles=x['loops']
    vid=x['vid']
    matidx=np.zeros(len(vid),np.int16)
    matidx[triangles]=mi[:,None]
    assert np.all(matidx[triangles]==mi[:,None])
    # Blender authoring version has individual adjustable materials. For the
    # game, use two draws with linear albedo / metal / weave controls in UVs.
    tube=next(i for i,s in enumerate(x['names']) if s=='register')
    sections=x['groups'][vid[triangles]]==tube
    assert np.all(sections==sections[:,:1])
    ids=mi if full else sections[:,0]
    colors=x['colors']
    def finish(slot):
        if slot in ['Horn','Mail','Silver']:return [.74,.294]
        if slot in ['Enamel']:return [.41,.198]
        if slot in ['Cuir','Ironwood']:return [.043,.387]
        return [.008,.614]
    trims=np.array([finish(slot) for slot in x['slots']]) if 'trims' not in x else x['trims']
    jobs=[(mesh,k,slot,ids==k) for k,slot in enumerate(('Mantle','Register'))]
    if full:
        tube_mesh=dict(name='DispatchCase',primitives=[])
        doc['nodes'][24]['children'].append(len(doc['nodes']))
        doc['nodes'].append(dict(mesh=len(doc['meshes']),skin=0,name='DispatchCase'))
        doc['meshes'].append(tube_mesh)
        jobs=[(part,k,slot,(ids==k)&(sections[:,0]==(part is tube_mesh))) for k,slot in enumerate(x['slots']) for part in (mesh,tube_mesh)]
    tags={}
    for target,k,name,mask in jobs:
        if not np.any(mask):continue
        corners=triangles[mask].ravel()
        src,local=np.unique(corners,return_inverse=True)
        vertices=vid[src]
        # Merge adjacent face corners only where normals, all UVs and color
        # agree. A plain vertex-index weld would leak gold onto the cloth.
        a=np.column_stack((vertices,norm[src].round(5),tc[src].round(5),matidx[src]))
        _,sel,back=np.unique(a,axis=0,return_index=True,return_inverse=True)
        src=src[sel]
        v=vid[src]
        attrs=dict(POSITION=put(pos[v],'VEC3',bounds=True),NORMAL=put(norm[src],'VEC3'),
                   TEXCOORD_0=put(tc[src],'VEC2'),JOINTS_0=put(j[v],'VEC4',5123),WEIGHTS_0=put(w[v],'VEC4'))
        if full:
            color=colors[k].tolist()+[1.]
            metal,rough=trims[k]
        else:
            color=[.1,.1,.1,1]
            metal,rough=.3,.47
            pal=colors[matidx[src]]
            bands=trims[matidx[src]]
            attrs.update(TEXCOORD_1=put(np.c_[pal[:,0],1-pal[:,1]],'VEC2'),
                         TEXCOORD_2=put(np.c_[pal[:,2],1-bands[:,0]],'VEC2'),
                         TEXCOORD_3=put(np.c_[bands[:,1],1-matidx[src]/16.],'VEC2'))
        mat=dict(name='Mat_'+str(name),doubleSided=True,pbrMetallicRoughness=dict(baseColorFactor=color,metallicFactor=metal,roughnessFactor=rough))
        if name not in tags:
            tags[name]=len(doc['materials'])
            doc['materials'].append(mat)
        target['primitives'].append(dict(attributes=attrs,indices=put(back.ravel()[local],'SCALAR',5125),material=tags[name]))
    if full:
        # Keep each authored clip on its original rig. Only timing and local
        # transforms are copied. The selected court clip is the corrected take.
        for add in sorted(SRC.parents[1].glob('*/*.glb')):
            if add.parent.name in ['r01','Court01']:continue
            g=GLB(add)
            assert g.doc['nodes']==f.doc['nodes']
            mapping={}
            for ac in g.doc['animations']:
                act=copy.deepcopy(ac)
                for s in act['samplers']:
                    for attr in ('input','output'):
                        i=s[attr]
                        if i not in mapping:
                            arr=g.accessor(i)
                            prop=g.doc['accessors'][i]['type']
                            mapping[i]=put(arr,prop,bounds=(attr=='input'))
                        s[attr]=mapping[i]
                doc['animations'].append(act)
        names=[a['name'] for a in doc['animations']]
        assert len(set(names))==25 and len(names)==25
        doc['asset']['generator']='Bianjing / Tailor. Original courier and modular kit'
    path=(directory or DEST)/('Tailor.glb' if full else package+'.glb')
    return serialize(doc,blob,path)

def validate():
    f=GLB(SRC)
    g=GLB(DEST/'NightPost.glb')
    ns=f.doc['nodes']
    assert g.doc['skins'][0]['joints']==f.doc['skins'][0]['joints']
    sk=g.doc['skins'][0]
    inverse=g.accessor(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
    refs=np.stack(sample(g,{},0))[sk['joints']]
    assert np.allclose(refs@inverse,np.eye(4),atol=2e-6)
    assert len(g.doc['meshes'][0]['primitives'])==2
    records=[]
    for prim in g.doc['meshes'][0]['primitives']:
        attr=prim['attributes']
        a={key:g.accessor(value) for key,value in attr.items()}
        nn=np.linalg.norm(a['NORMAL'],axis=1)
        assert np.allclose(nn,1.,atol=2e-5),(min(nn),max(nn))
        idx=g.accessor(prim['indices']).ravel()
        assert max(idx)<len(nn)
        assert np.allclose(a['WEIGHTS_0'].sum(axis=1),1.)
        assert a['JOINTS_0'].max()<len(inverse)
        v=a['POSITION'][idx.reshape(-1,3)]
        area=.5*np.linalg.norm(np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]),axis=1)
        records.append(dict(part=g.doc['materials'][prim['material']]['name'],vertices=len(nn),
            triangles=len(v),collapsed=int(sum(area<1.e-12)),area=float(sum(area))))
    print(records)
    return records

def tailor():
    f,v,refs=geometry()
    x=dict(np.load(DEST/'Fittings.npz'))
    assert json.loads((DEST/'pattern.json').read_text())['sha256']==hashlib.sha256(SRC.read_bytes()).hexdigest()
    j,w=bind(x,f)
    digests={('Tailor' if full else 'NightPost'):build(x,f,j,w,full) for full in [False,True]}
    report=dict(digests=digests,draws=validate(),joints=len(refs),basis=str(SRC.relative_to(ROOT)),
                source='Original fitted geometry from bian_mantle.py on the project Tripo courier rig')
    (DEST/'Fittings.json').write_text(json.dumps(report,indent=2))

if __name__=='__main__':
    if '--measure' in sys.argv:sizes()
    else:tailor()
