"""Physical envelopes of the exported Swift. The plate test uses triangle
distance, the bridge checks use lower envelopes in 10 cm transverse stations.
No gameplay or animation signoff is inferred from passing here.
"""
import sys, json
import numpy as np
from grain_pike import triangles
from grain_sweep import cue,ROOT,canal,pike,LENGTH,PIVOT
from traffic_check import envelope,geometry
from grain_rig import *
from trimesh.triangles import closest_point
from functools import lru_cache

def basis(angle):
    c=cos(angle);s=sin(angle)
    return np.array([(c,0.,s),(0.,1.,0.),(-s,0.,c)])
@lru_cache(None)
def rig(q):
    parts=[]
    for name,p,a,s in groups(q):
        v=geometry(name)
        parts.append((v*np.array(s))@basis(a)+p)
    return np.concatenate(parts)
def deck_distance(arch,rad,point):
    low=arch.min(1)
    high=arch.max(1)
    pt=np.array(point)
    best=999.
    for p in np.array_split(pt,32):
        i,j=np.where(np.all((p[:,None,:]<high+.318)&(p[:,None,:]>low-.318),axis=2))
        if i.size:
            n=closest_point(arch[j],p[i])
            gaps=np.linalg.norm(n-p[i],axis=1)-rad
            best=min(float(np.min(gaps)),best)
    return best
def heel_clear():
    deck=triangles('Tidegrain')
    section=deck[np.all((deck.max(1)>[2.8,-1.41,.635])&(deck.min(1)<[5.9,-.56,2.62]),axis=1)]
    samples=np.arange(8.,25.,.008)
    ends=np.array([pike(cue.vessel(t)) for t in samples])
    pos=ends[:,0,:]
    d=(ends[:,1,:]-pos)/LENGTH
    heel=deck_distance(section,.034,pos)
    lower=np.vstack([pos+x*d for x in np.arange(.002,1.1,.04)])
    # Filter the highly lifted points before testing the lower stave.
    lower=lower[(lower[:,2]<1.38)&(lower[:,0]<5.064)]
    toe=deck_distance(section,.034,lower[::4])
    grips=np.linalg.norm(pos-PIVOT,axis=1)
    return dict(samples=len(samples),heel=heel,lower=toe,end_z=float(pos[:,2].min()),rear_limit=float(grips.min()))
def stay_clear():
    deck=triangles('Tidegrain')
    # The end prone on the cabin. Skip the two hinge cheeks and pivot axle.
    mesh=rig(1.)
    flat=mesh@basis(radians(ANGLE))+HINGE
    top=deck[(deck.max(1)[:,0]<.48)&(deck.max(1)[:,2]>1.83)]
    test=flat[(flat[:,0]<.106)&(flat[:,2]<2.62)]
    return dict(samples=len(test),tip_z=float(flat[:,2].max()),over_cabin=deck_distance(top,0.,test))
def limits(hz=30):
    hull=geometry('Tidegrain')
    winch=geometry('TideCrab')+WHEEL
    master=np.vstack([hull,winch])
    bound=[]
    for name,y in (('Rainbow',0.),('Reed',-62.)):
        lows,w=envelope(name)
        frames=0
        left=(-28 if name=='Reed' else 6)
        right=(-4 if name=='Reed' else 34)
        part={}
        width=0.;head=0.;aft=0.
        for t in np.arange(left,right,1./hz):
            b=cue.vessel(t)
            if abs(b['y']-y)>w+9:continue
            frames+=1
            base=(b['x'],b['y'],b['z'])
            M=np.array(canal.basis(b['yaw'],b['pitch'],b['roll']))
            shaft=rig(b['sail'])@basis(radians(b['fold']*ANGLE))+HINGE
            riders=[]
            for x,u,z in [*HELMS,(-4.55,.03,.861)]:
                for sx in [-.322,0.,.322]:
                    for sy in [-.281,0.,.281]:
                        riders.append([x+sx,u+sy,z+1.945])
            for k,v in [('hull',master),('rig',shaft),('heads',np.array(riders))]:
                G=v@M+base
                width=max(width,float(np.abs(G[:,0]-3.15).max()))
                head=max(head,float(G[:,1].max()-b['y']))
                aft=max(aft,float(b['y']-G[:,1].min()))
                x=G[np.abs(G[:,1]-y)<w+.114]
                if not len(x):continue
                idx=np.floor(x[:,0]*10+70).astype(int)
                gap=lows[idx]-x[:,2]
                i=gap.argmin()
                if k not in part or part[k]['gap']>gap[i]:
                    part[k]=dict(gap=float(gap[i]),pos=x[i].round(4).tolist(),t=float(t),lean=float(b['fold']))
        bound.append(dict(name=name,frames=frames,width=width,aft=aft,fore=head,parts=part))
    return bound
def main(hz=30):
    out={'heel':heel_clear(),'stowed':stay_clear(),'bridges':limits(hz),'rate':hz}
    (ROOT/'QA/GrainClear.json').write_text(json.dumps(out,indent=1))
    print(out,flush=True)
    assert out['heel']['heel']>.052 and out['heel']['lower']>.051
    assert out['stowed']['over_cabin']>.011
    for f in out['bridges']:
        assert len(f['parts'])==3 and min(v['gap'] for v in f['parts'].values())>.021
if __name__=='__main__':main(int(sys.argv[1]) if len(sys.argv)>1 else 30)
