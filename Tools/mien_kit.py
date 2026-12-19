"""Build and verify the fitted derivatives. No external API calls."""
from mien_shapes import *
import argparse
from collections import defaultdict

def wardrobe():
    rows=json.loads((ROOT/'Content/River/Data/Riverfolk.json').read_text(encoding='utf8'))['residents']
    data=json.loads((ROOT/'Design/grip_variants.json').read_text())
    names=sorted({'FerryRunner'}|{r['skin'] for r in rows})
    assert set(names)==set(POSES)
    imports={n:['Mien']+['Mien'+v for v in data if n in data[v]] for n in names}
    return dict(imports=imports,actors=[r['id'] for r in rows])
def load(name,rev):
    path=ROOTS/name/'Prepared'/rev/(name+'.glb')
    file=GLB(path)
    info=file.doc
    skin=info['skins'][0]
    geo=info['meshes'][0]['primitives'][0]
    attrs=geo['attributes']
    counts=len(skin['joints'])
    a={k:file.accessor(v) for k,v in attrs.items()}
    w=np.zeros((len(a['POSITION']),counts))
    np.add.at(w,(np.arange(len(w))[:,None],a['JOINTS_0'].astype(int)),a['WEIGHTS_0'])
    w/=w.sum(axis=1,keepdims=True)
    return Bunch(attrs=a,weight=w,path=path,sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                 bind=file.accessor(skin['inverseBindMatrices']),skin=skin,
                 faces=file.accessor(geo['indices']).reshape(-1,3),
                 morphs={key:file.accessor(d['POSITION']).astype('d') for key,d in
                        zip(info['meshes'][0].get('extras',{}).get('targetNames',[]),geo.get('targets',[]))})
def max_norm(x):
    return float(np.linalg.norm(x,axis=1).max(initial=0.))
def normal(p,f):
    a,b,c=p[f].transpose(1,0,2)
    return np.cross(b-a,c-a)
# Stress positions measured in the fitting study and a deliberately strong
# envelope at the corners. Aperture inversion is judged only on facial skin.
POSE_TEST=np.r_[np.eye(5),[
    [.95,.09,.13,.0,.64],[.31,.79,.06,.1,.08],[.22,.08,.71,.99,.72],
    [.84,.14,.35,.84,.77],[.61,.62,.17,.54,.52],[.02,.03,.0,1.,.93]]]
def check(n,v):
    src=v[4:] or 'r01'
    base=load(n,src);face=load(n,v)
    receipt=json.loads((face.path.parent/'measurements.json').read_text())
    assert receipt['source_sha256']==base.sha256 and receipt['sha256']==face.sha256
    assert face.skin['joints']==base.skin['joints'] and np.array_equal(base.bind,face.bind)
    assert list(face.morphs)==CHANNELS
    initial=base.attrs['POSITION']
    N=len(initial)
    p=face.attrs['POSITION'].astype('d')
    assert np.isfinite(p).all() and np.isfinite(face.weight).all()
    assert np.array_equal(base.attrs['TEXCOORD_0'],face.attrs['TEXCOORD_0'][:N])
    changed_weight=float(np.abs(base.weight-face.weight[:N]).max())
    # Check the hand centres, wrists, hips and props with their own bound
    # positions. Also check unmodified vertices at the hem and feet.
    ss=read_face(n)
    local=(initial-np.round(ss.at,3))@BASIS*UNIT+ORIGIN
    other=(np.abs(local[:,0]-162)>150.)|(local[:,1]>418.)
    outer=max_norm((p[:N]-initial)[other])*1000.
    delta=np.array(list(face.morphs.values()))
    other_shape=max(max_norm(d[:N][other]) for d in delta)*1000.
    assert 0<=changed_weight<1.e-5
    verts=np.flatnonzero(np.linalg.norm(delta,axis=-1).max(axis=0)>1.e-6)
    f=face.faces
    use=(np.max(face.attrs['TEXCOORD_1'][f,0],axis=1)<.0001)&np.isin(f,verts).any(axis=1)
    f=f[use]
    surface=normal(p*1.e3,f)
    area=np.linalg.norm(surface,axis=1)
    fail=[]
    identity=ROOT/'Content/River/Data/Likeness.json'
    profiles=[r['profile'] for r in json.loads(identity.read_text())['actors'] if r['skin']==n] if identity.exists() else []
    # The fit and all clips use the same head region. Restrict the extra
    # calculations to facial triangles and their local vertex indices.
    idx,subset=np.unique(f,return_inverse=True)
    squeeze=subset.reshape(f.shape)
    local=p[idx]
    for val in POSE_TEST:
        gesture=local+np.einsum('j,jik->ik',val,delta[:5,idx,:])
        for extra in [[0.,0.,0.,0.]]+profiles:
            uvw=gesture+np.einsum('j,jik->ik',extra,delta[5:,idx,:])
            nn=normal(uvw*1.e3,squeeze)
            product=np.sum(surface*nn,axis=1)
            ratio=product/np.maximum(1e-9,area**2)
            rev=(area>.016)&(ratio<0.)
            fail.append([int(rev.sum()),round(float(area[rev].sum()*.5),4)])
    result=dict(name=n,form=v,vertices=len(p),tris=len(face.faces),same_bind=True,weight_error=changed_weight,
                max_outside_mm=outer,morph_outside_mm=other_shape,sha256=face.sha256,
                profiles=len(profiles),worst=max(fail,key=lambda pair:pair[1]),stress=fail)
    print(n,v,'weight',round(changed_weight,9),'outer',round(outer,5),round(other_shape,5),'worst',result['worst'],flush=True)
    return result

def assemble(names,write_mesh,include_base=True):
    rows=[]
    table=wardrobe()
    for name,forms in table['imports'].items():
        if names and name not in names:continue
        for form in forms:
            if not include_base and form=='Mien':continue
            if write_mesh:write(name,form[4:] or 'r01')
            rows.append(check(name,form))
    out=PANELS/('AllForms.json' if not names and include_base else 'SomeForms.json')
    out.write_text(json.dumps(rows,indent=2))
    print(len(rows),'forms',sum(v['vertices'] for v in rows),'verts',sum(v['tris'] for v in rows),'triangles',flush=True)
    return rows
if __name__=='__main__':
    arg=argparse.ArgumentParser()
    arg.add_argument('names',nargs='*')
    arg.add_argument('--build',action='store_true')
    arg.add_argument('--stage',action='store_true')
    arg.add_argument('--hands',action='store_true')
    options=arg.parse_args()
    result=assemble(options.names,options.build,not options.hands)
    if options.stage:
        assert not options.names and not options.hands
        assert all(max(row['max_outside_mm'],row['morph_outside_mm'])<.005 for row in result)
        assert all(row['worst'][1]<.1 for row in result)
        (ROOT/'Design/mien.json').write_text(json.dumps(wardrobe(),indent=2)+'\n')
