"""Conservative camera-only occupancy in the dressed city.

A lantern or a tree in a modular storefront often has no physics body.
Rasterise the source GLBs, in the same transforms as the level, in 10 cm
cells. 8^3 cells form a brick. Only write nonempty bricks. Characters,
props on their sockets and the travelling boats remain dynamic. Zeros in
this field never imply free space for movement or a walkable floor.
"""
import collections, json, struct
from pathlib import Path
from stride_rig import GLB, ROOT
import numpy as np
from scipy.spatial.transform import Rotation
from placement import EFFECTS
lib=ROOT/'SourceAssets/Architecture'
def points(k):
    g=GLB(lib/('SM_'+k+'.glb'))
    assert len(g.doc['nodes'])==1
    for prim in g.doc['meshes'][0]['primitives']:
        xyz=g.accessor(prim['attributes']['POSITION'])[:,[0,2,1]].astype(np.float32)
        # Split long edges repeatedly. Dense trim is done on the first pass.
        faces=g.accessor(prim['indices']).astype(int).reshape(-1,3)
        yield xyz
        # A single mountainside can have hundreds of thousands of faces.
        # Split in small batches, bounding the temporary longest-edge arrays.
        for first in range(0,len(faces),12288):
            yield from bisect(xyz[faces[first:first+12288]])

def bisect(t):
    while len(t):
        if len(t)>120000:
            mid=len(t)//2
            yield from bisect(t[:mid])
            yield from bisect(t[mid:])
            return
        e=t-np.roll(t,-1,axis=1)
        lengths=np.einsum('ijk,ijk->ij',e,e)
        keep=lengths.max(axis=1)>.122**2
        if not np.any(keep):break
        corners=t[keep]; ids=lengths[keep].argmax(axis=1)
        ix=np.arange(len(ids))
        a=corners[ix,ids];b=corners[ix,(ids+1)%3];c=corners[ix,(ids+2)%3]
        mean=(a+b)*.5
        yield mean
        t=np.concatenate((np.stack([a,mean,c],axis=1),np.stack([b,c,mean],axis=1)))

def pose(o):
    z,y,x=np.deg2rad([o['yaw'],-o['pitch'],-o['roll']])
    return Rotation.from_euler('ZYX',[z,y,x]).as_matrix()@np.diag(o['scale'])

def main():
    city=json.loads((ROOT/'Design/city.json').read_text(encoding='utf8'))['objects']
    items=collections.defaultdict(list)
    for o in city:
        if o['mesh'] in EFFECTS or o['folder'].startswith(('Rain/','Weather','Horizon/','Canal/Water')):continue
        items[o['mesh']].append(o)
    # Keep the existing cells. Extend along the branch to the ferry,
    # upper walkways, willow trees, lanterns and two-storey lion gallery.
    field=np.zeros((304,340,32,8,8),dtype=np.uint8)
    total=0
    for name,rows in items.items():
        maps=[(pose(o).T,np.asarray(o['p'])) for o in rows]
        for scene in points(name):
            if len(rows)>3:
                pos=np.round(scene/.038).astype(np.int32)
                hashed=pos@np.array([1,10000,100000000],np.int64)
                scene=scene[np.unique(hashed,return_index=True)[1]]
            for m,v in maps:
                x,y,z=np.floor((scene@m+v)*10).astype(np.int32).T
                mask=(x>=-968)&(x<1464)&(y>=-992)&(y<1728)&(z>=4)&(z<256)
                if not mask.any():continue
                x,y,z=x[mask],y[mask],z[mask]
                np.bitwise_or.at(field,(121+(x>>3),124+(y>>3),z>>3,x&7,y&7),(1<<(z&7)).astype('u1'))
                total+=len(x)
    dest=ROOT/'Content/River/Data/Lens.bricks'
    ix=np.argwhere(field.any(axis=(3,4)))
    if not len(ix) or not np.any(ix[:,1]>=248):
        raise ValueError('No coverage beyond the quay')
    temp=dest.with_suffix('.partial')
    with temp.open('wb') as f:
        f.write(struct.pack('<4sI',b'VIS1',len(ix)))
        for x,y,z in ix:
            f.write(struct.pack('<iii',x-121,y-124,z))
            f.write(field[x,y,z].tobytes())
    assert temp.stat().st_size==8+len(ix)*76
    temp.replace(dest)
    print(len(items),sum(map(len,items.values())),total,len(ix),dest.stat().st_size)
if __name__=='__main__':main()
