"""Sample the cylindrical grip of the ten cup-bearing characters.
Same binding as RiverBanquet::Serve. World positions and rotation are
factored out. The outer radial envelope includes the foot and the bowl.
Tests transformed finger vertices rather than intersections of triangles.
"""
from wine_host import *
from handcraft import flat,BASIS
from willow import contact

def measure(name):
    BASIS[name]=contact(name)
    r=Rig(name,'MienStem')
    raw=Rig(name,'Mien')
    o=banquet(r,base(r),False)
    xyz=(raw.v-raw.P['hand_r'])*np.array([-1.,1.,1.])*100
    tip=flat(name,'r',xyz)[:,0]
    pads=np.flatnonzero((r.weight(['hand_r'])>.611)&(tip>4.01))
    assert len(pads)>500
    pivot=o.P['hand_r']+o.Q['hand_r']@np.array([-.098,.009,-.012])
    up=o.Q['hand_r']@np.array([-.155,0.,.988])
    local=r.skin(o,pads)-pivot[:,None,:]
    axis=unit(.74*up+.26*Y)
    height=(local*axis[:,None,:]).sum(-1)*100
    radius=np.sqrt(np.maximum(((local*100)**2).sum(-1)-height*height,0))
    wall=np.interp(height,[-6.6,-6.2,-6.1,-5.7,-5.2,-4.4,3.4,4.2,4.6,5.3,7.4,9.5,9.6,9.7],
                   [0,.3,3.5,3.9,3.4,1.7,1.7,1.9,3.3,4.4,5.3,5.7,5.3,0])
    error=(radius-wall)*10.
    peak=max(float(-error.min()),0.)
    air=max(float(error.min(1).max()),0.)
    # Hand-painted rim and gold binding have a small bevel. Stay clear
    # of either end even halfway between the shoulder extremes.
    tilt=float(np.degrees(np.arccos(axis[:,1].min())))
    assert peak<.55 and air<3.8 and tilt<12.,(name,peak,air,tilt)
    return dict(frames=len(local),points=len(pads),overlap_mm=round(peak,3),
                nearest_gap_mm=round(air,3),inclination_deg=round(tilt,3))

if __name__=='__main__':
    heights={k:measure(k) for k in CERAMIC}
    for k,v in heights.items():print(k,v,flush=True)
    path=ROOT/'Design/StemClearance.json'
    body=(json.dumps(heights,sort_keys=True,indent=1)+'\n').encode('utf8')
    if '--save' in sys.argv:path.write_bytes(body)
    else:assert path.read_bytes()==body
