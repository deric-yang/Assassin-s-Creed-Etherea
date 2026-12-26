"""Occlusion witnesses from the upper lane, the crossing and the canal.
Includes dressed blockout primitives, static terrain, greenery and Tripo
props. Does not account for opacity maps, crowds, lighting or view distance.
"""
from pathlib import Path
import numpy as np
import json
from collections import defaultdict
from loft_lens import RayMeshIntersector,trimesh,ROOT
from shelter import glb,pose

EYES=np.array([(-243,21.13,-18.98),(-238.8,24.45,-19.61),
               (-229.42,24.45,-23.314),(-222.05,24.45,-21.852),
               (-244.,10.,-18.91),(-243.7,33.85,-18.91)])
RINGS=[17.,21.,26.,31.,35.,38.,41.,44.,46.]
CROWN=(-153.36,-8.966)

def items(catalog,foundry,*,bounds_m=None):
    """Do not discard a backdrop because its pivot lies outside the view.
    The old ornamental west apron used the same cube as a floor. It has no
    collision and appeared neither in city.json nor in the terrain kits.
    """
    lower,upper=bounds_m if bounds_m is not None else ((-245.,-10.,-24.),(-153.,34.,47.))
    bounds={k:(np.array(v['min']),np.array(v['max'])) for k,v in catalog.items()}
    def visible(k,p,yaw=0,pitch=0,roll=0,scale=(1.,1.,1.),**extra):
        tm=np.frombuffer(pose(p,yaw,pitch,roll,scale),'f4').reshape((4,4)).T
        a,b=bounds[k]
        mid=tm[:3,:3]@((a+b)*.5)+tm[:3,3]
        ext=abs(tm[:3,:3])@((b-a)*.5)
        if not (np.any(mid-ext>upper) or np.any(mid+ext<lower)):
            yield k,tm
    for v in json.loads((ROOT/'Design/city.json').read_bytes())['objects']:
        k=v['mesh']
        if k not in catalog or (bounds_m is None and k.startswith(('Votive','Sutra'))):continue
        yield from visible(k,**v)
    for v in json.loads((ROOT/'Design/layout.json').read_bytes())['boxes']:
        if not v['dress']:continue
        name='Block/'+v['name']
        bounds[name]=np.full(3,-.5),np.full(3,.5)
        yield from visible(name,scale=v['size'],**v)
    for row in (ROOT/'Content/River/Data/Quarters.txt').read_text('ascii').splitlines():
        if not row.startswith(('bay ','bud ')):continue
        _,k,*v=row.split()
        x,y,z,a,b,d,s,t,u,h,r,layer,flag=map(float,v)
        if bounds_m is None and k in ('DuskSpring','DuskShaft','DuskDrift','DuskCanal'):continue
        if h:
            extent=np.array(foundry[k]['extent_m'])
            assert extent[2]>0
            lo=extent*np.array([-.5,-.5,0.])/extent[2]
            bounds[k]=lo,lo+extent/extent[2]
            s,t,u=s*h,t*h,u*h
        yield from visible(k,[x,y,z],a,b,d,[s,t,u])

def geometry(key,catalog,foundry):
    if key.startswith('Block/'):
        mesh=trimesh.creation.box()
        return mesh.vertices,mesh.faces
    if key in foundry:
        from foundry import surface
        xyz,tri=surface(ROOT/foundry[key]['source'])
        mid=(xyz.min(0)+xyz.max(0))*.5
        mid[2]=xyz[:,2].min()
        return (xyz-mid)/np.ptp(xyz[:,2]),tri
    return glb(key,catalog[key])

def test():
    catalog=json.loads((ROOT/'SourceAssets/Architecture/kit.json').read_bytes())
    lod=defaultdict(list)
    foundry=json.loads((ROOT/'Design/Foundry.json').read_bytes())
    for name,tm in items(catalog,foundry):lod[name].append(tm)
    p=np.repeat(EYES,len(RINGS),axis=0)
    q=np.tile(np.array([(*CROWN,z)for z in RINGS]),(len(EYES),1))
    lengths=np.linalg.norm(q-p,axis=1)
    rays=(q-p)/lengths[:,None]
    result=np.full(len(q),1e5)
    blockers=['']*len(q)
    allhits=[]
    for key,instances in lod.items():
        vertices,faces=geometry(key,catalog,foundry)
        cells=faces.reshape((-1,3))
        for tm in instances:
            v=vertices@tm[:3,:3].T+tm[:3,3]
            # A large triangle can cover the ray fan with all vertices
            # outside its bounding box. Keep any overlapping AABB.
            keep=np.ones(len(cells),dtype=bool)
            for i,(l,b) in enumerate([(-245,-153),(-10,34),(-24,47)]):
                corner=v[:,i][cells]
                keep &= (corner.max(1)>l)&(corner.min(1)<b)
            selected=cells[keep]
            if not selected.size:continue
            nd,j=np.unique(selected.ravel(),return_inverse=True)
            tree=RayMeshIntersector(trimesh.Trimesh(v[nd],j.reshape(-1,3),process=False))
            hit,index,_=tree.intersects_location(p,rays,multiple_hits=False)
            dist=np.linalg.norm(hit-p[index],axis=1)
            mask=dist<lengths[index]-3.8
            if not mask.any():continue
            allhits.append((key,len(hit[mask]),tuple(np.round(tm[:3,3],1).tolist())))
            for i,w in zip(index[mask],dist[mask]):
                if w<result[i]:
                    blockers[i]=key
                    result[i]=w
    print('hits by instance',sorted(allhits,key=lambda v:-v[1]))
    for n in range(len(EYES)):
        print(n,' '.join(str(z)+':'+(blockers[n*len(RINGS)+i]or '-') for i,z in enumerate(RINGS)))
    print('total',len(result),'free',sum(result>lengths))
    return result.reshape((len(EYES),-1))>1e4
def verify():
    views=test()
    # The forest of lanterns hides the tower on either side of the
    # crossing. In the four clear lanes, preserve at least its top six
    # stories and reveal progressively more from the upper parapet.
    assert views[:4,-6:].all(), views
    assert np.all(views[:4].sum(1)>=[8,7,6,6]), views
    assert not views[4:].any(), 'An unbroken roof went missing'

if __name__=='__main__':verify()
