"""Measure the bend through each short cuff in the Tripo bind pose.
Usage: python Tools/cuff_fit.py [role ...] [--prepare]
The fit is offline. The skin, palm frames and all motion assets stay shared.
"""
import argparse,json
import numpy as np
from stride_rig import Rig,ROOT,SIGN,mag
import willow as fit


def band(b,s):
    keys=['upperarm_'+s,'lowerarm_'+s,'hand_'+s]
    q=b.P[keys[1]]
    # Slice in the transverse plane of each posed-out arm. The centre of
    # the outside sleeve is a diagnostic proxy, not a hand target.
    ix=(np.abs(b.v[:,0]-q[0])<.019)&(b.weight(keys)>.5)
    assert ix.sum()>18
    return q,ix


def report(b,c):
    d=mag(b.v-c.v)
    assert np.array_equal(b.tri,c.tri) and np.allclose(b.w,c.w,atol=1.e-7)
    assert np.array_equal(b.uv,c.uv)
    fixed=(b.weight(['hand_l','hand_r','Head'])>.69)|(b.v[:,1]<.756)
    assert np.max(d[fixed])<2.e-6,(b.name,np.max(d[fixed]))
    assert np.max(d)<.078 and np.min(mag(c.n))>.9999
    # Ignore topology seams. They have no projected area.
    tri=b.tri[(d[b.tri]>.0005).any(axis=1)]
    def surface(v):
        i,j,k=v[tri].transpose((1,0,2))
        return np.cross(j-i,k-i)
    a,p=surface(b.v),surface(c.v)
    good=mag(a)>1.e-6
    ratio=mag(p)[good]/mag(a)[good]
    flip=int(((a[good]*p[good]).sum(axis=1)<0).sum())
    assert flip==0,(b.name,flip)
    res={'fixed':int(fixed.sum()),'fixed_mm':round(float(d[fixed].max()*1.e3),5),
         'faces':len(tri),'flips':flip,'shift_mm':round(float(d.max()*1.e3),3),
         'area_1_99':np.round(np.percentile(ratio,[1,99]),3).tolist()}
    for s in 'rl':
        e,sel=band(b,s)
        def radius(v):
            a,z=np.percentile(v[sel][:,1:],[3,97],axis=0)
            return round(float(mag((a+z)*.5-e[1:])*1000.),2)
        r,t=radius(b.v),radius(c.v)
        assert t<r,(b.name,s,t,r)
        res['section_'+s+'_mm']=[r,t]
    return res


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('roles',nargs='*')
    ap.add_argument('--prepare',action='store_true')
    args=ap.parse_args()
    approved=json.loads(fit.LEDGER.read_bytes())
    for k in args.roles or fit.CUFFS:
        if k not in fit.CUFFS:raise ValueError(k)
        row=approved[k]
        base=Rig(k,'Flow')
        body=Rig(row['source'],'r01')
        fit.TRIAL.mkdir(exist_ok=True,parents=True)
        # Measure the same source with and without the secondary field.
        import copy
        before=copy.copy(body)
        before.v,before.n,_=fit.adapt(body,base,cuffs=False)
        before.P=base.P
        after=copy.copy(body)
        after.v,after.n,_=fit.adapt(body,base)
        after.P=base.P
        info=report(before,after)
        print(k,info,flush=True)
        if args.prepare:
            dest=fit.CAST/k/'Prepared/Willow'/(k+'.glb')
            digest=fit.pack(body,base,dest)
            assert digest['triangles']==row['fitted']['triangles']
            assert fit.contact(k)==row['contacts']
            first={p:row[p] for p in ('source','height_cm','jobs')}
            first.update(fitted=digest)
            (fit.TRIAL/('Fit'+k+'.json')).write_bytes(json.dumps(first,indent=2).encode())
            fit.finish(k,row['face'],list(row['variants']),prefix='')


if __name__=='__main__':main()
