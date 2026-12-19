"""Compare the bound components of the travel case and the rigid hat.
All samples use the actual glTF clips. Blended states still need an engine check.
"""
from mantle_fit import *
from scipy.spatial.transform import Rotation
from scipy.spatial import cKDTree
from math import ceil
from functools import lru_cache
TRACES=ROOT/'QA/PostFrames.npz'
def matrix():
    A=np.eye(4)[[2,0,1,3]]
    A[1]*=-1
    return A
def poses(hz=10):
    # Head and spine rigid skinning matrices for every body clip.
    matches={}
    A=matrix()
    for file in sorted(SRC.parents[1].glob('*/*.glb')):
        if file.parent.stem=='Court01':continue
        g=GLB(file)
        ns=g.doc['nodes']
        sk=g.doc['skins'][0]
        joints=np.array(sk['joints'])
        indices={ns[n]['name']:i for i,n in enumerate(joints)}
        use=[indices['Head'],indices['spine_03']]
        inverse=g.accessor(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)[use]
        root=np.stack(sample(g,{},0))
        assert np.allclose(root[joints[use]]@inverse,np.eye(4),atol=2.e-5)
        for clip in g.doc['animations']:
            dt=max(float(g.accessor(k['input']).max()) for k in clip['samplers'])
            for t in np.linspace(0.,dt,1+ceil(dt*hz)):
                head,spine=A@(np.stack(sample(g,clip,t))[joints[use]]@inverse)@A.T
                matches[clip['name']+'_'+str(round(t,4))]=np.linalg.inv(head)@spine
    print(len(matches),'samples')
    return list(matches),np.array(list(matches.values()))

def meshes():
    hat=GLB(ROOT/'SourceAssets/Architecture/SM_RainHat.glb')
    points=[];tri=[]
    count=0
    for prim in hat.doc['meshes'][0]['primitives']:
        p=hat.accessor(prim['attributes']['POSITION'])[:,[0,2,1]]
        tri.append(count+hat.accessor(prim['indices']).astype(np.int32).ravel().reshape(-1,3))
        points.append(p)
        count+=len(p)
    H=Rotation.from_euler('xy',[-.76,-4.2],degrees=True).apply(np.vstack(points)*[.678,.678,.938])+[-.029,0,1.678]
    equip=GLB(DEST/'NightPost.glb')
    prim=equip.doc['meshes'][0]['primitives'][1]
    v=equip.accessor(prim['attributes']['POSITION'])[:,[2,0,1]]*[1,-1,1]
    ii=equip.accessor(prim['indices']).astype(np.int32).ravel().reshape(-1,3)
    return H,np.vstack(tri),v,ii

def store(hz=10):
    h,hi,b,bi=meshes()
    names,mats=poses(hz)
    np.savez(TRACES,h=h,hi=hi,b=b,bi=bi,names=names,mats=mats)
    return (h,b,names,mats)
def bounds(h,b,names,mats,delta=None,stride=1):
    h=np.unique(h.round(5),axis=0)
    b=np.unique(b.round(5),axis=0)
    # Relative minimum distances between sample vertices. Only a diagnostic,
    # NOT evidence that the surfaces do not cross. See post_intersection.py.
    tree=cKDTree(h)
    if delta is not None:b=delta(b)
    b=b[b[:,2]>1.24]
    out={}
    for m,label in zip(mats[::stride],names[::stride]):
        sel=b@m[:3,:3].T+m[:3,3]
        dist,j=tree.query(sel[sel[:,2]>1.405][::stride],distance_upper_bound=.107)
        out[label]=round(100.*float(dist.min(initial=.108)),3)
    for key in sorted(set(k.split('_')[0] for k in out)):
        low=min((v,k) for k,v in out.items() if k.startswith(key+'_'))
        print(low[1],low[0],sum(1 for k,v in out.items() if v<.6 and k.startswith(key+'_')))
    return out
if __name__=='__main__':store(int(sys.argv[1]) if len(sys.argv)>1 else 10)
