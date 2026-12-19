"""Press and release measured on the travelling mesh with the live finger shapes.
Units are centimetres in Unreal world space. Surface scores use gameplay
collision boxes near the berth, not a triangle-level test of ornamental wood.
"""
import sys,json
from stride_replay import *
from silk_takes import HAND

@lru_cache(maxsize=1)
def palms():
    r=Rig('FerryRunner','Wanderer')
    g=GLB(CAST/'FerryRunner/Prepared/Flow/Wanderer.glb')
    b=g.doc['meshes'][0]
    p=b['primitives'][0]
    v=g.accessor(p['attributes']['POSITION'])
    assert np.array_equal(v,r.v)
    targets=b['extras']['targetNames']
    return r,np.stack([g.accessor(p['targets'][targets.index(k)]['POSITION']) for k in HAND])

def fingertips(m,idx,rows,side):
    # Blend shapes are applied in bind space, before weighted rotation.
    r,target=palms()
    keep=r.weight(['hand_'+side])>.58
    j=r.j[keep]
    w=r.w[keep]
    v=r.v[keep]
    deform=target[:,keep]
    q=at(m.Q,r.names)[idx]
    p=at(m.P,r.names)[idx]
    out=[]
    for lo in range(0,len(idx),48):
        s=slice(lo,lo+48)
        bind=v+np.einsum('ik,kvj->ivj',rows[idx[s],16:26],deform)
        offsets=bind[:,:,None,:]-r.base[j,:3,3]
        points=mul(q[s,j],offsets)+p[s,j]
        out.append(np.sum(points*w[None,:,:,None],axis=2))
    return np.concatenate(out)@UE*100.

@lru_cache(maxsize=1)
def blocks():
    from placement import Scheme,Layout
    scheme=Scheme(Layout())
    return list(scheme.solids)+[b for b in scheme.town.boxes if b['block']]

def solid(hand,lip):
    depth=None
    for b in blocks():
        v=np.asarray(b['p'])*100.
        half=np.asarray(b['size'])*50.
        a=np.deg2rad(b['yaw'])
        b1=np.deg2rad(b.get('pitch',0.))
        ca,sa,cb,sb=np.cos(a),np.sin(a),np.cos(b1),np.sin(b1)
        basis=np.array([[ca*cb,-sa,-ca*sb],[sa*cb,ca,-sa*sb],[sb,0,cb]])
        if np.any(np.abs((lip-v)@basis)>half+190):continue
        d=(half-np.abs((hand-v)@basis)).min(-1).max(1)
        depth=d if depth is None else np.maximum(depth,d)
    return depth

def measure(case):
    _,m=replay(case)
    folder=ROOT/'Saved/Checks'/case
    report=json.loads((folder/'report.json').read_text(encoding='utf-8-sig'))
    a=np.genfromtxt(folder/'Channel.csv',delimiter=',',names=True)
    rows=np.fromfile(folder/'Seams.bin','<f4').reshape(-1,report['seam_floats'])
    assert len(rows)==m.n==len(a) and np.allclose(rows[:,0],m.frame)
    assert rows.shape[1]==26+2340
    first=np.flatnonzero(m.mode==21)
    if not len(first):
        # A kick goes directly from the wall into free fall, without a crest.
        if np.any((m.mode[:-1]==20)&(m.mode[1:]==0)):
            from stride_latch import measure_latch
            return [measure_latch(case)]
        raise ValueError(f'{case}: missing crest or wall kick')
    starts=first[np.r_[True,np.diff(first)>1]]
    samples=[]
    for j in starts:
        lip=np.array([a[k][j] for k in ('lipX','lipY','lipZ')])
        face=np.array([a[k][j] for k in ('inX','inY')])
        idx=np.arange(j,np.flatnonzero((m.mode!=21)&(m.time>m.time[j]))[0])
        crown=idx[np.isin(m.labels[idx],['Crown','Vault'])]
        if len(crown)==0:continue
        info=dict(lip=lip.tolist(),index=int(j),phase=str(m.labels[j-1]))
        for side,release in [('l',.414),('r',.348)]:
            key='hand_'+side
            pts=fingertips(m,idx,rows,side)
            dep=(pts-lip)[:,:,:2]@face
            z=pts[:,:,2]-lip[2]
            model=solid(pts,lip)
            assert model is not None
            peak=lambda arr,ix:[round(float(arr[ix].max()),3),round(float(m.time[idx[ix[arr[ix].argmax()]]]),4)]
            on=np.flatnonzero((np.isin(m.labels[idx],['Crown','Vault']))&(m.age[idx]>.204)&(m.age[idx]<release))
            h=m.P[key][idx[on]]
            assert len(h)
            speed=mag(np.diff(m.P[key][idx],axis=0))*100./m.dt[idx[1:]]
            data=dict(n=len(on),error=round(float(mag(h-h[0]).max()*100.),4),
                        depth=peak(model,np.arange(len(idx))),solid=peak(model,crown-j),
                        gap=round(float(-model[on].min()),3),spread=round(float(model[on].max()),3),
                        lead=int(on[0]),handSpeed=round(float(speed.max()),2),
                        plane=peak(np.minimum(dep,-z).max(1),crown-j))
            info[side]=data
            print(case,side,info['phase'],data['error'],'load',data['spread'],data['gap'],
                  'solid',data['depth'],'press',data['solid'],'tip',data['handSpeed'])
        samples.append(info)
    # Shallow ledges are stepped out of, without loading the palms.
    # Preserve an empty press list and keep missing high mantles fatal.
    if not samples and np.all(m.labels[first]=='Wade'):
        print(case,'low sill, no loaded palm')
    else:
        assert samples,case
    (folder/'Press.json').write_text(json.dumps(samples,indent=2))
    return samples

if __name__=='__main__':
    for case in sys.argv[1:]:measure(case)
