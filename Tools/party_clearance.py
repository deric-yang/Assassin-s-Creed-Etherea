"""Measure the gable band against opposing walls, then audit actual overlapping
triangles at the lower eaves separately. Uses the measured Blender GLBs in metres.
"""
import json
from functools import lru_cache
import numpy as np
from loft_views import roofs,ROOT
import shelter
table=json.loads((ROOT/'SourceAssets/Architecture/kit.json').read_text())
@lru_cache(None)
def tris(name):
    v,i=shelter.glb(name,table[name])
    return v[i.reshape(-1,3)]
def trim(a,lo,hi):
    return a[((a.max(1)>=lo)&(a.min(1)<=hi)).all(1)]
def collisions(m,n):
    # Separating planes for two triangles, including in-plane normals of edges.
    m=trim(m,n.min((0,1)),n.max((0,1)))
    if not len(m):return []
    n=trim(n,m.min((0,1)),m.max((0,1)))
    if not len(n):return []
    pairs=[]
    nlo=n.min(1);nhi=n.max(1)
    for i,t in enumerate(m):
        overlap=np.flatnonzero(((t.max(0)>=nlo)&(t.min(0)<=nhi)).all(1))
        for j in overlap:pairs.append((i,j))
    if not pairs:return []
    out=[]
    for start in range(0,len(pairs),4096):
        u,v=np.asarray(pairs[start:start+4096]).T
        aa=m[u];bb=n[v]
        dx=np.roll(aa,-1,1)-aa;dy=np.roll(bb,-1,1)-bb
        nx=np.cross(dx[:,0],dx[:,1])[:,None,:];ny=np.cross(dy[:,0],dy[:,1])[:,None,:]
        axes=np.concatenate([nx,ny,np.cross(dx,nx),np.cross(dy,ny),
            np.cross(dx[:,:,None,:],dy[:,None,:,:]).reshape(-1,9,3)],axis=1)
        ax=axes/np.maximum(1e-12,np.linalg.norm(axes,axis=-1,keepdims=True))
        a=ax@aa.transpose(0,2,1);b=ax@bb.transpose(0,2,1)
        sep=np.maximum(a.min(2)-b.max(2),b.min(2)-a.max(2))
        ii=~(sep>1e-6).any(1)
        if ii.any():out.extend(np.maximum(aa[ii].min(1),bb[ii].min(1)).tolist())
    return out
def run():
    rows=roofs()
    report=[]
    for a in rows:
        for s in a.flush:
            others=[b for b in rows if a.id!=b.id and s*a.local(b.p)[1]>0 and abs(a.local(b.p)[0])<.68]
            b=min(others,key=lambda b:s*a.local(b.p)[1])
            mine=tris(a.name).astype('f8');theirs=tris(b.name)
            theirs=a.local(theirs.reshape(-1,3)@b.frame+b.p).reshape(-1,3,3)
            mine[:,:,1]*=s;theirs[:,:,1]*=s
            gen=mine[mine[:,:,2].max(1)>4.05]
            other=theirs[(theirs[:,:,2].max(1)>4.05)&(theirs[:,:,2].min(1)<=gen[:,:,2].max())]
            gap=(other[:,:,1].min()-gen[:,:,1].max())*np.linalg.norm(a.frame[1])
            at=mine[mine[:,:,2].max(1)>a.z-.065]
            along=theirs[(theirs[:,:,2].max(1)>a.z-.065)&(theirs[:,:,2].min(1)<=gen[:,:,2].max())]
            hits=collisions(at,along)
            report.append(dict(source=a.id,side=s,name=a.name,next=b.id,near=b.name,
                               lower_bound_cm=round(float(gap)*100,4),eave_hit_samples=len(hits),
                               lo=np.min(hits,0).round(3).tolist() if hits else [],
                               hi=np.max(hits,0).round(3).tolist() if hits else []))
    assert len(report)==24
    (ROOT/'QA/SharedEndGaps.json').write_text(json.dumps(report,indent=1))
    print('Shared roofs',len(report),'minimum gable clearance above 4.05 m in cm',min(p['lower_bound_cm'] for p in report))
    for p in report:
        if p['eave_hit_samples'] or p['lower_bound_cm']<1:print('Review',p['source'],p['side'],p['next'],p['eave_hit_samples'],p['lo'],p['hi'])
    assert all(p['lower_bound_cm']>1 and not p['eave_hit_samples'] for p in report)
if __name__=='__main__':run()
