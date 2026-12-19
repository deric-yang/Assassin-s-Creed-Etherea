"""Inspect plain cross-sections in the child rigs' outstretched bind."""
from stride_rig import *
from scipy.spatial import ConvexHull
def section(r,v,s,cm):
    root=r.P['hand_'+s]
    p=(v-root)*100.
    x=-p[:,0]*SIGN[s]-cm
    t=r.tri.reshape(-1,3)
    a=t.reshape(-1)
    b=t[:,[1,2,0]].reshape(-1)
    ok=(x[a]<=0.)&(x[b]>0.)
    a=a[ok];b=b[ok]
    pts=p[a,1:]+(p[b,1:]-p[a,1:])*(x[a]/(x[a]-x[b]))[:,None]
    hull=ConvexHull(pts)
    mid=(pts.min(0)+pts.max(0))*.5
    radius=np.ptp(pts,0)
    return np.r_[mid,radius,hull.area]
def matrix(r,v,d=range(0,16,2)):
    return {s:np.array([section(r,v,s,z) for z in d]) for s in SIGN}

from small_coats import young,HEMS
import json

def compare():
    rows={}
    for name in HEMS:
        origin=Rig(name,'Mien')
        prev,_,joints=young(origin,False)
        r=Rig(name,'Small')
        after=Rig(name,'Clasp')
        assert np.array_equal(r.v,after.v)
        def normal(q):
            a,b,c=q[r.tri].transpose(1,0,2)
            return np.cross(b-a,c-a)
        a,b=normal(prev),normal(r.v)
        flip=np.where((a*b).sum(axis=1)<-1.e-12)[0]
        palm=r.weight(['hand_l','hand_r'])>.69
        delta=mag(r.v-prev)
        slip=delta[palm].max()*1000.
        joint=max(mag(joints[k]-r.P[k])*1000. for k in joints)
        stats=dict(bone_mm=float(joint),palm_mm=float(slip),flipped=len(flip),
                   max_mm=float(delta.max()*1000.),before={},after={})
        assert slip<.003 and joint<.001 and not len(flip)
        print(name,'max delta mm',round(stats['max_mm'],4),'joint',round(joint,6),'palm',round(slip,6))
        for side in SIGN:
            d=[1.5,3.,5.,7.,9.]
            for kind,v in [('before',prev),('after',r.v)]:
                section=matrix(r,v,d)[side][:,-1]
                stats[kind][side]=section.round(4).tolist()
                print(kind,side,'cm',section.round(2))
            assert min(stats['after'][side])>10.75
        rows[name]=stats
    (ROOT/'QA/Kin/Cuffs.json').write_text(json.dumps(dict(distance_cm=d,
        measure='convex perimeter in cm, cross-section proximal to wrist, fitted bind pose',results=rows),indent=2))
if __name__=='__main__':compare()
