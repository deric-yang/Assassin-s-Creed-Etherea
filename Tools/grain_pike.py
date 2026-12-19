"""Check a swept length of the stave against the actual exported rail, both bridges."""
from grain_sweep import *
from traffic_check import GLB
from trimesh.triangles import closest_point
def triangles(name):
    file=GLB(ROOT/f'SourceAssets/Architecture/SM_{name}.glb')
    a=[]
    for p in file.doc['meshes'][0]['primitives']:
        xyz=file.accessor(p['attributes']['POSITION'])[:,[0,2,1]]
        a.append(xyz[file.accessor(p['indices']).reshape(-1,3)])
    return np.concatenate(a).astype('f8')
def measure(n,frequency=45):
    arch=triangles(n)
    if n=='Reed':arch[:,:,1]-=62.
    # Only beamwork which could intersect the ferrule.
    mask=np.all(arch.min(1)<np.array([5.,1.,4.]),1)&np.all(arch.max(1)>[3.,-75.,.55],1)
    arch=arch[mask]
    low=arch.min(1); high=arch.max(1)
    print(n,'mesh faces',len(arch),flush=True)
    base=0. if n=='Rainbow' else -34.
    worst=1.e3
    worst_heel=99.
    at=0.;pin=[];hits=[];worst_at=()
    for t in np.arange(base+6.,base+33.,1./frequency):
        # Reed is approached from below y=-62, around t=-16.
        b=cue.vessel(t)
        a,z=pike(b)
        foot,tip=(np.array(canal.where(b,x)) for x in (a,z))
        ds=(foot-tip)/LENGTH
        # The contact button is a brass sphere. Sample its thinner stem at 12 mm intervals.
        h=np.arange(0.,LENGTH,.012)
        line=tip+ds*h[:,None]
        radii=np.where(h<=.055,.045,.034)
        subset=np.where(np.all((line.min(0)<high+.056)&(line.max(0)>low-.056),axis=1))[0]
        if not len(subset):continue
        row,tri=np.where(np.all((line[:,None,:]<high[subset]+.056)&(line[:,None,:]>low[subset]-.056),axis=2))
        tri=subset[tri]
        if row.size:
            nearest=closest_point(arch[tri],line[row])
            errs=np.linalg.norm(nearest-line[row],axis=-1)-radii[row]
            ix=errs.argmin()
            f=errs[ix]
            where=nearest[ix]
            desc=(round(float(t),4),np.round(where,4).tolist(),round(float(h[row[ix]]),4))
            if f<worst:
                worst=f
                worst_at=desc
            if f<-.0002:hits.append(desc)
            if 15.<t<20.109:pin.append(abs(f))
            a=errs[h[row]>.065]
            if len(a):worst_heel=min(worst_heel,a.min())
    return dict(arch=n,frames=(27*frequency),hold=len(pin),touch=max(pin or [0.]),hits=len(hits),
                first_hit=hits[0] if hits else None,worst=worst,worst_heel=worst_heel,where=worst_at)
if __name__=='__main__':
    result=[measure(n) for n in ('Rainbow','Reed')]
    (ROOT/'QA/GrainPike.json').write_text(json.dumps(result,indent=2))
    print(result)
    assert all(q['hits']==0 for q in result)
    assert result[0]['hold']>200 and result[0]['touch']<.0002
