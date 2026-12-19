"""Checks on the actual exported GLBs and the transformed street rectangles."""
import json,math,hashlib
from itertools import combinations
from weave_motion import GLB,ROOT
import numpy as np
from shelter import pose,KIT
def module(i):
    key='Stoneway'+str(i)
    source=KIT/('SM_'+key+'.glb')
    digest=hashlib.sha256(source.read_bytes()).hexdigest()
    assert digest==json.loads((KIT/'kit.json').read_text())[key]['sha256']
    g=GLB(source)
    rec={'mesh':key,'sha256':digest}
    for pr in g.doc['meshes'][0]['primitives']:
        mat=g.doc['materials'][pr['material']]['name'].removeprefix('Mat_')
        pts=g.accessor(pr['attributes']['POSITION'])
        idx=g.accessor(pr['indices']).astype(int).reshape(-1,3)
        a,b,c=pts[idx].transpose(1,0,2)
        cross=np.cross(b-a,c-a)
        zero=np.linalg.norm(cross,axis=1)<1.e-10
        assert not np.any(zero),(i,mat,zero.sum())
        if mat in ('RiverFlag','PlaneLeaf'):
            assert (cross[:,1]>-1e-10).all(),(i,mat)
            assert pts[:,1].min()>0
            if mat=='RiverFlag':
                assert pts[:,1].max()<=.01761
                assert np.max(np.abs(pts[:,[0,2]])/[3.6,4.32])<=1.00001
                area=round(float(cross[:,1].sum()*.5),4)
                assert 57<area<61.4
                rec['top_m2']=area
        rec[mat]={'triangles':len(idx),'heights_mm':np.round(pts[:,1].astype(float)*1000.,2)[[np.argmin(pts[:,1]),np.argmax(pts[:,1])]].tolist()}
    return rec

def main():
    modules=[module(i) for i in range(6)]
    objects=json.loads((ROOT/'Design/city.json').read_text())['objects']
    ps=[o for o in objects if o['mesh'].startswith('Stoneway')]
    spans=[]
    total=0
    areas=0
    for i,o in enumerate(ps):
        assert not o['shadow'] and o['yaw']%90==0 and o['p'][2]==0.
        length,breadth,_=o['scale']
        total+=7.2*length
        areas+=7.2*8.64*length*breadth
        t=np.frombuffer(pose(**o),np.float32).reshape(4,4)
        corners=np.array([[i,j,0,1] for i in (-3.6,3.6) for j in (-4.32,4.32)])@t
        lo,hi=corners[:,:2].min(0),corners[:,:2].max(0)
        spans.append((lo,hi,o['folder'],i))
    overlaps=0
    for a,b in combinations(spans,2):
        collide=np.minimum(a[1],b[1])-np.maximum(a[0],b[0])
        if np.all(collide>2.e-5):raise RuntimeError(('Overlap',a,b))
        overlaps+=1
    for p in spans:
        for a,b,where in [
            ((-13.,-250.),(13.,250.),'river'),
            ((-15.,-64.4),(15.,-59.6),'north deck'),
            ((-17.,-4.3),(17.,4.3),'arch deck'),
            ((-58.12,38.65),(-22.41,43.35),'leat'),
            ((25.10,-58.42),(49.38,-45.48),'pitch')]:
            assert not np.all(np.minimum(p[1],b)-np.maximum(p[0],a)>2.e-5),(p,where)
    report=dict(modules=modules,area_m2=round(areas,3),length_m=round(total,3),laid=len(ps),pairs=overlaps)
    print({k:v for k,v in report.items() if k!='modules'})
    (ROOT/'QA/Flagstone.json').write_text(json.dumps(report,indent=1))
if __name__=='__main__':main()
