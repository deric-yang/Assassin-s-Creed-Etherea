"""Compare the actual two prop transforms logged by parasolSeams to the
two Blender export meshes in local centimetres. No material displacement,
joint extrapolation or assumption of a fixed umbrella is made.
"""
import bpy,numpy as np,json,struct,sys
from pathlib import Path
from mathutils.bvhtree import BVHTree
from functools import lru_cache
ROOT=Path(__file__).resolve().parents[1]
ARCH=ROOT/'SourceAssets/Architecture'
@lru_cache(maxsize=32)
def model(piece):
    # glTF binary buffer in metres. x y z on disk are x z y in the editor.
    blob=(ARCH/('SM_'+piece+'.glb')).read_bytes()
    assert blob[:4]==b'glTF'
    count=int.from_bytes(blob[12:16],'little')
    doc=json.loads(blob[20:20+count])
    assert not (set(doc['nodes'][0])&{'translation','rotation','matrix','scale'})
    offset=count+28
    def attr(i):
        a=doc['accessors'][i]
        b=doc['bufferViews'][a['bufferView']]
        kind={5126:'f',5123:'H',5125:'I',5121:'B'}[a['componentType']]
        assert 'byteStride' not in b
        return np.frombuffer(blob,kind,count=a['count']*(3 if a['type']=='VEC3' else 1),
                         offset=offset+a.get('byteOffset',0)+b.get('byteOffset',0))
    verts=[];triangles=[];start=0
    for part in doc['meshes'][0]['primitives']:
        v=attr(part['attributes']['POSITION']).reshape(-1,3)[:,[0,2,1]]*100.
        triangles.append(start+attr(part['indices']).astype('i').reshape(-1,3))
        verts.append(v)
        start+=len(v)
    return np.vstack(verts),np.vstack(triangles).tolist()
@lru_cache(maxsize=16)
def tree(piece):
    v,f=model(piece)
    return BVHTree.FromPolygons(v.tolist(),f,all_triangles=True)
args=sys.argv[sys.argv.index('--')+1:]
source=ROOT/'QA'/('play_'+args[0]+'.log')
lookup={q['id']:q['mesh'] for q in json.loads((ROOT/'Design/millinery.json').read_text())}
people={r['id']:r for r in json.loads((ROOT/'Content/River/Data/Riverfolk.json').read_text())['residents']}
expected=set(r for r in lookup if people[r].get('canopy'))
records={}
for line in source.read_text(encoding='utf8',errors='replace').splitlines():
    if 'BIAN seams ' not in line:continue
    key,paper,view,frame,*values=line.split('BIAN seams ')[1].strip().split()
    assert people[key]['canopy']==paper,(key,paper)
    T=np.array(values,dtype=float).reshape(4,3)
    piece=lookup[key]
    mesh=tree(paper)
    p,faces=model(piece)
    positions=p@T[1:]+T[0]
    pts=positions.tolist()
    hat=BVHTree.FromPolygons(pts,faces,all_triangles=True)
    intersections=hat.overlap(mesh)
    item=records.setdefault(key,dict(piece=piece,umbrella=paper,views={},touches=0,nearest_cm=1000.,hit=[]))
    item['views'][view]=item['views'].get(view,0)+1
    if intersections:
        item['touches']+=len(intersections)
        item['hit'].append([view,frame])
    # Monitor the rod and paper leaf separately. Samples on the actual mesh
    # provide an upper bound on minimum clearance, not a proof of distance.
    radial=np.linalg.norm(positions[:,:2],axis=1)
    ids=np.unique(np.r_[np.argsort(radial)[:12],np.argsort(positions[:,2])[-15:]])
    distance=min(mesh.find_nearest(pts[i])[3] for i in ids)
    if distance<item['nearest_cm']:
        item.update(nearest_cm=round(distance,4),view=view,frame=frame)
dest=ROOT/'QA/Millinery'/(args[0]+'.json')
dest.write_text(json.dumps(records,indent=1))
print('BIAN umbrella samples',sum(sum(q['views'].values()) for q in records.values()),len(records),'heads')
assert set(records)==expected,(set(records),expected-set(records))
assert all(len(q['views'])==2 and min(q['views'].values())>=6 for q in records.values())
print('BIAN closest vertices',sorted((q['nearest_cm'],k) for k,q in records.items())[:4])
assert not any(q['touches'] for q in records.values()),[(k,q['touches']) for k,q in records.items() if q['touches']]
