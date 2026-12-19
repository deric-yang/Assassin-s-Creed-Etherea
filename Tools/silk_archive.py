"""Portable, self-contained version of the travel rig, assembled from
our prepared meshes and released clips. No changes to the source rig.
Transient UE cloth, contact and socket animation belong to the live takes.
"""
import copy,hashlib,json
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation as Rot
from stride_rig import GLB,ROOT,CAST,Rig
from weave_motion import serialize

SOURCE=CAST/'FerryRunner'
OUT=ROOT/'Distribution/Workshop'
FAM=('Flow','Risers','Acclaim','PondWalk','Clatter','Booth','Woodcuts','Oarside','Quay')
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
class Stitch:
    def __init__(self):
        self.sources={}
        skin=self.read(SOURCE/'Prepared/Flow/Wanderer.glb')
        self.doc=d=copy.deepcopy(skin.doc)
        self.blob=bytearray(skin.binary)
        d['asset']={'generator':'Bianjing / Windward, fitted over the original Tripo rig','version':'2.0'}
        d['animations']=[]
        self.bones=list(d['skins'][0]['joints'])
        self.bind=skin.accessor(d['skins'][0]['inverseBindMatrices'])
        assert self.bones==[22,21,12,11,10,1,0,5,4,3,2,9,8,7,6,16,15,14,13,20,19,18,17]
        assert len(d['meshes'][0]['extras']['targetNames'])==19
        self.lengths={}
    def read(self,p):
        self.sources[p.relative_to(ROOT).as_posix()]=sha(p)
        return GLB(p)
    def view(self,raw,draw=None):
        b=self.blob
        b.extend(b'\0'*(-len(b)%4))
        n=len(self.doc['bufferViews'])
        data=dict(buffer=0,byteOffset=len(b),byteLength=len(raw))
        if draw:data['target']=draw
        self.doc['bufferViews'].append(data)
        b.extend(raw)
        return n
    def put(self,arr,desc,typ=5126,draw=34962,bounds=False):
        cast={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}
        a=np.ascontiguousarray(arr,dtype=cast[typ])
        assert np.isfinite(a).all()
        if typ!=5126:assert (np.asarray(arr)==a).all()
        q=dict(bufferView=self.view(a.tobytes(),draw),componentType=typ,count=len(a),type=desc)
        if bounds:
            q.update(min=np.atleast_1d(a.min(axis=0)).tolist(),max=np.atleast_1d(a.max(axis=0)).tolist())
        n=len(self.doc['accessors'])
        self.doc['accessors'].append(q)
        return n
    def animate(self):
        d=self.doc
        for series in FAM:
            g=self.read(SOURCE/'Prepared'/series/'FerryRunner.glb')
            assert g.doc['nodes']==d['nodes'][:25]
            if series=='Flow':
                for name in ['materials','images','textures','samplers']:
                    d[name]=copy.deepcopy(g.doc[name])
                for im in d['images']:
                    old=g.doc['bufferViews'][im['bufferView']]
                    a=old.get('byteOffset',0)
                    im['bufferView']=self.view(g.binary[a:a+old['byteLength']])
                assert np.allclose(g.accessor(g.doc['skins'][0]['inverseBindMatrices']),self.bind)
            for a in copy.deepcopy(g.doc['animations']):
                name=a['name']
                assert name not in self.lengths
                old={}
                def transfer(index):
                    if index not in old:
                        t=g.doc['accessors'][index]
                        arr=g.accessor(index)
                        if t['type']=='SCALAR':
                            arr=arr.ravel()
                            assert np.all(np.diff(arr)>0)
                            self.lengths[name]=dict(series=series,samples=len(arr),duration=round(float(arr[-1]),6))
                        if t['type']=='VEC4':
                            assert np.allclose(np.linalg.norm(arr,axis=1),1.,atol=3.e-5)
                            arr=arr/np.linalg.norm(arr,axis=1)[:,None]
                        old[index]=self.put(arr,t['type'],t['componentType'],None,t['type']=='SCALAR')
                    return old[index]
                for s in a['samplers']:
                    for tag in ('input','output'):s[tag]=transfer(s[tag])
                for chan in a['channels']:assert chan['target']['node'] in self.bones
                d['animations'].append(a)
        assert len(self.lengths)==54 and {'PullProof','Vault','Oarside','Springboard'}.issubset(self.lengths)
    def part(self,name,primitives):
        d=self.doc
        node=dict(name=name,mesh=len(d['meshes']),skin=0)
        d['nodes'][24]['children'].append(len(d['nodes']))
        d['nodes'].append(node)
        d['meshes'].append(dict(name=name,primitives=primitives))
    def sew(self):
        # Export each dye as a separate material so the user can change
        # the palette directly in Blender without the UE lookup shader.
        g=self.read(SOURCE/'Windward/Windward.glb')
        d=self.doc
        assert self.bones==g.doc['skins'][0]['joints']
        assert np.allclose(g.accessor(g.doc['skins'][0]['inverseBindMatrices']),self.bind)
        receipt=SOURCE/'Windward/Windward.json'
        self.sources[receipt.relative_to(ROOT).as_posix()]=sha(receipt)
        meta=json.loads(receipt.read_bytes())
        assert meta['hash']==sha(SOURCE/'Windward/Windward.glb')
        offset=len(d['materials'])
        for name,(color,metal,rough) in meta['slots'].items():
            rgb=np.frombuffer(bytes.fromhex(color),dtype=np.uint8)/255.
            linear=np.where(rgb>.04045,((rgb+.055)/1.055)**2.4,rgb/12.92)
            d['materials'].append(dict(name='Thread_'+name,doubleSided=True,
                pbrMetallicRoughness=dict(baseColorFactor=linear.tolist()+[1.],metallicFactor=metal,roughnessFactor=rough)))
        total=0
        for name,p in zip(('Windward','Blackwood'),g.doc['meshes'][0]['primitives']):
            attrs=p['attributes']
            src={k:g.accessor(n) for k,n in attrs.items()}
            labels=np.rint((1.-src['TEXCOORD_3'][:,1])*16.).astype(int)
            tri=g.accessor(p['indices']).reshape(-1,3)
            assert (np.ptp(labels[tri],axis=1)==0).all()
            subset=[]
            for k in np.unique(labels):
                sub=tri[labels[tri[:,0]]==k]
                if not len(sub):continue
                idx,faces=np.unique(sub.ravel(),return_inverse=True)
                vs={}
                for tag in ('POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0'):
                    acc=g.doc['accessors'][attrs[tag]]
                    data=src[tag][idx].copy()
                    if tag=='JOINTS_0':data[src['WEIGHTS_0'][idx]==0]=0
                    vs[tag]=self.put(data,acc['type'],acc['componentType'],bounds=tag=='POSITION')
                subset.append(dict(attributes=vs,indices=self.put(faces,'SCALAR',5123,34963),material=offset+int(k)))
                total+=len(sub)
            self.part(name,subset)
        assert total==meta['triangles']
    def brim(self):
        g=self.read(ROOT/'SourceAssets/Architecture/SM_RainHat.glb')
        head=self.bones.index(next(i for i,n in enumerate(self.doc['nodes']) if n['name']=='Head'))
        base=len(self.doc['materials'])
        self.doc['materials'].extend(copy.deepcopy(g.doc['materials']))
        # Static mesh X,Z,Y -> UE actor X,Y,Z -> skin -Y,Z,X.
        xyz=np.eye(3)[[0,2,1]]
        skin=np.array([[0.,-1.,0.],[0.,0.,1.],[1.,0.,0.]])
        aim=skin@Rot.from_euler('YX',[-6.67,-.76],degrees=True).as_matrix()@xyz
        assert np.linalg.det(aim)>.9999
        offset=skin@np.array([-.0516,0.,1.7074])
        subset=[]
        for p in g.doc['meshes'][0]['primitives']:
            attrs=p['attributes']
            v=g.accessor(attrs['POSITION'])@aim.T+offset
            n=g.accessor(attrs['NORMAL'])@aim.T
            j=np.zeros((len(v),4),np.uint16)
            w=np.zeros((len(v),4),float)
            j[:,0]=head;w[:,0]=1.
            a=dict(POSITION=self.put(v,'VEC3',bounds=True),NORMAL=self.put(n,'VEC3'),
                   TEXCOORD_0=self.put(g.accessor(attrs['TEXCOORD_0']),'VEC2'),
                   JOINTS_0=self.put(j,'VEC4',5123),WEIGHTS_0=self.put(w,'VEC4'))
            subset.append(dict(attributes=a,indices=self.put(g.accessor(p['indices']).ravel(),'SCALAR',5123,34963),
                               material=base+p['material']))
        self.part('RainHat',subset)
    def finish(self):
        OUT.mkdir(parents=True,exist_ok=True)
        path=OUT/'Windward.glb'
        key=serialize(self.doc,self.blob,path)
        test=GLB(path)
        receipt=dict(sha256=key,sources=self.sources,motions=self.lengths,objects={},
                 morphs=self.doc['meshes'][0]['extras']['targetNames'],
                 notes=['PBR rendering of the prepared travel rig. Clothing fastenings and head socket in their travelling settings.',
                        'UE contact offsets, garment simulation, expression curves and changing props are evaluated during play.'])
        for mesh in test.doc['meshes']:
            total=0
            for p in mesh['primitives']:
                a=p['attributes']
                v=test.accessor(a['POSITION'])
                j=test.accessor(a['JOINTS_0'])
                w=test.accessor(a['WEIGHTS_0'])
                f=test.accessor(p['indices']).ravel()
                assert f.max()<len(v) and len(f)%3==0
                assert np.allclose(w.sum(1),1.,atol=2.e-5)
                assert j.max()<len(self.bones)
                assert p['material']<len(test.doc['materials'])
                total+=len(f)//3
            receipt['objects'][mesh['name']]=total
        assert key==sha(path)
        (OUT/'Windward.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf8')
        print(receipt['objects'],len(self.lengths),path,key)
if __name__=='__main__':
    p=Stitch()
    p.animate()
    p.sew()
    p.brim()
    p.finish()
