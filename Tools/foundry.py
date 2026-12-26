"""Offline provenance and fit checks for the new Tripo props. Never calls a provider."""
import hashlib,json,struct,sys
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
LIBRARY=ROOT/'SourceAssets/Characters'
CATALOG=ROOT/'Design/Foundry.json'

def sha(p):
    with p.open('rb') as s:return hashlib.file_digest(s,'sha256').hexdigest()

def read(p):
    return json.loads(p.read_text(encoding='utf-8'))

def history(key,part):
    src=LIBRARY/key
    request=read(src/(part+'.request.json'))
    record=read(src/(part+'.result.json'))
    assert record['status']=='success'
    row={k:record[k] for k in ('task_id','type','completed_at','credits_consumed','cost_amount','currency') if k in record}
    # Only authored text and production parameters. No signed downloads or access records.
    row['parameters']={k:v for k,v in request.items() if k in ('prompt','negative_prompt','face_limit','model','pbr','texture','spec','rig_type','out_format')}
    if part!='check':
        file=src/(part+'.glb')
        row['source']=file.relative_to(ROOT).as_posix()
        row['sha256']=sha(file)
        assert row['sha256']==read(src/(part+'.sha256.json'))['sha256']
    return row

def decode(src):
    raw=src.read_bytes()
    magic,version,size,n,chunk=struct.unpack_from('<4sIII4s',raw)
    assert magic==b'glTF' and version==2 and size==len(raw) and chunk==b'JSON'
    doc=json.loads(raw[20:n+20])
    def accessor(k):
        a=doc['accessors'][k]
        v=doc['bufferViews'][a['bufferView']]
        t={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]
        d=np.dtype({5121:'B',5123:'H',5125:'I',5126:'f'}[a['componentType']])
        return np.ndarray((a['count'],t),d,raw,offset=n+28+v.get('byteOffset',0)+a.get('byteOffset',0),
                          strides=(v.get('byteStride',t*d.itemsize),d.itemsize))
    return doc,accessor

def surface(src):
    doc,acc=decode(src)
    assert len(doc['meshes'])==1 and len(doc['meshes'][0]['primitives'])==1
    assert not any(k in n for n in doc['nodes'] for k in ('matrix','rotation','translation','scale'))
    p=doc['meshes'][0]['primitives'][0]
    assert p.get('mode',4)==4
    a=p['attributes']
    xyz=acc(a['POSITION'])[:,[0,2,1]].astype(float)
    normals=acc(a['NORMAL'])
    uv=acc(a['TEXCOORD_0'])
    tris=acc(p['indices']).reshape(-1,3)
    assert np.isfinite(xyz).all() and np.isfinite(uv).all() and np.isfinite(normals).all()
    assert tris.max()<len(xyz) and len(xyz)==len(uv)==len(normals)
    return xyz,tris

def strike(xyz,tri):
    # Exact tip at t=0.79 s in RiverRitual. Sample just over the boundary as well
    # as triangle interiors so the test cannot miss an edge crossing the disk.
    at=np.array([92,0,2098-(389**2-43**2)**.5-1621])
    pts=295.2*(xyz-(xyz.max(0)+xyz.min(0))*.5)+[0,0,147.6]
    q=pts[tri]-at
    q=q[(np.min(np.abs(q[:,:,1:]),1)<21.).all(1)&(q[:,:,0].max(1)>-18)]
    furthest=-1000
    for i in range(13):
        for j in range(13-i):
            x,y,z=(q[:,0]*(12-i-j)/12+q[:,1]*i/12+q[:,2]*j/12).T
            furthest=max(furthest,x[y*y+z*z<17.1**2].max(initial=-1000))
    # 7.1 cm cross pin on the dragon fixture uses the actual opening.
    proj=pts[tri,1:3]-[0,278.55]
    edge=np.roll(proj,1,1)-proj
    u=np.clip(-np.sum(edge*proj,2)/np.maximum(1.e-14,np.sum(edge*edge,2)),0,1)
    clearance=float(np.linalg.norm(proj+edge*u[...,None],axis=2).min())
    assert -.08<=furthest<=.08 and abs(clearance-3.55)<.02,(furthest,clearance)
    return dict(strike_penetration_mm=round(10*furthest,3),pin_radius_clearance_mm=round(10*(clearance-3.55),3))

def record(key,cap):
    entry=history(key,'model')
    xyz,tri=surface(ROOT/entry['source'])
    assert cap in (256,512,1024,2048)
    entry.update(triangles=len(tri),vertices=len(xyz),extent_m=np.ptp(xyz,0).round(7).tolist(),texture_cap=cap)
    if key=='SoundingBronze':entry['fit']=strike(xyz,tri)
    return entry

def prepare(items):
    bank=read(CATALOG) if CATALOG.exists() else {}
    for arg in items:
        key,side=arg.split('=')
        assert key.isalnum()
        r=record(key,int(side))
        if key in bank:assert bank[key]['task_id']==r['task_id']
        bank[key]=r
        print(key,r['triangles'],r['extent_m'],r.get('fit',''))
    CATALOG.write_bytes((json.dumps(bank,indent=2,ensure_ascii=False,sort_keys=True)+'\n').encode())

if __name__=='__main__':prepare(sys.argv[1:])
