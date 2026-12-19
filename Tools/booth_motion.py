"""Body mechanics for the lane at the foot of Rainbow Bridge.
Metres, character coordinates (+X anatomical left, +Y up, +Z forward).
The contacts and their radii match bian_hawker and RiverFair.
"""
from stride_export import pack
from stride_correct import *
from scipy.interpolate import CubicSpline,PchipInterpolator
from types import SimpleNamespace
from pathlib import Path
import json

def track(t,*keys):
    v=np.array(keys,float)
    return PchipInterpolator(v[:,0],v[:,1:],axis=0)(t)
def gesture(r,clip,frames,basis='Rest'):
    m=r.read(basis)
    t=np.arange(0,frames+1)/60.
    d=np.arange(frames+1)%(m.n-1)
    return place(r,{k:v[d].copy() for k,v in m.Q.items()},m.P['pelvis'][d],clip,t)
def bend(r,m,hip,tilt,yaw,bank=0.,head=None):
    Q=m.Q
    spine=None
    for k,f in (('pelvis',.24),('spine_01',.45),('spine_02',.74),('spine_03',1.),
                ('clavicle_l',1.),('clavicle_r',1.),('neck_01',.8),('Head',.61)):
        lean=tilt*f
        if k in ['neck_01','Head'] and head is not None:lean=head*(.87 if k=='neck_01' else 1.)
        turner=turn(1,yaw*f)@turn(0,lean)@turn(2,bank*f)
        Q[k]=turner@Q[k]
        if k=='spine_03':spine=turner
    for s,sg in SIGN.items():
        for k in ['upperarm_','lowerarm_','hand_']:Q[k+s]=spine@Q[k+s]
        ankle=m.P['foot_'+s]
        delta=ankle-hip-Q['pelvis']@r.delta['thigh_'+s]
        leg(r,Q,s,delta,np.array([sg*.173,-.019,1.]),.001)
    m.P=r.fk(Q,hip)
def restore_hinge(r,Q,s):
    upper,fore,hand=['%s_%s'%(k,s) for k in ('upperarm','lowerarm','hand')]
    base=Q[upper]@unit(r.delta[fore])
    plane=Q[upper]@unit(np.cross(r.delta[fore],Z))
    v=Q[fore]@unit(r.delta[hand])
    signed=np.arctan2(np.sum(np.cross(base,v)*plane,axis=1),np.sum(base*v,axis=1))
    angle=np.clip(signed,.08,2.53)
    fit=between(v,mul(rot(angle[:,None]*plane),base))
    Q[fore]=fit@Q[fore]
    Q[hand]=fit@Q[hand]

def place_arm(r,m,s,wrist,attitude,pole=None):
    Q=m.Q
    point=m.P['upperarm_'+s]
    elbow(r,Q,s,wrist-point,pole,attitude,.976,True)
    m.P=r.fk(Q,m.P['pelvis'])

def flick(r):
    m=gesture(r,'TurnVane',76)
    t=m.time
    Q=m.Q
    body=smooth(.002,.437,t)*smooth(1.255,.684,t)
    fan=smooth(.0,.354,t)*smooth(1.26,.817,t)
    cross=smooth(.408,.714,t)
    hip=m.P['pelvis']+np.c_[.015*body,-.046*body,.035*body]
    bend(r,m,hip,body*.143,body*(.07+.163*cross),.034*body,fan*.367)
    rests={k:v.copy() for k,v in Q.items()}
    initial=Q['hand_r'].copy()
    start=m.P['hand_r'].copy()
    lift=smooth(.024,.371,t)*smooth(1.239,.848,t)
    # Tip of the middle finger in the scanned right hand. Measure against
    # the rim on the outward stroke and drop away before reaching back.
    pad=np.array([-.15952,-.00004,-.00056])
    angle=-.841+1.75*np.clip((t-.4)/.2,0.,1.)**1.26
    retreat=(1.-smooth(.169,.4,t))*.165+smooth(.6,.889,t)*.206
    contact=np.c_[-.21+.0775*np.sin(angle),1.235-.0775*np.cos(angle),.5005-retreat]
    contact[:,1]+=.072*(1.-smooth(.181,.393,t))-.12*smooth(.6,.923,t)
    contact[:,0]+=-.077*(1.-smooth(.146,.388,t))+.029*smooth(.6,.844,t)
    aim=turn(1,np.pi*.5+.126*cross-.11)@turn(2,.038)@turn(0,.055)
    desired=mix(initial,aim,lift)
    wrist=lerp(start,contact-aim@pad,lift[:,None])
    pole=np.c_[-.138-.048*fan,-.339+.004*fan,-.052+.067*body]
    for _ in range(6):
        place_arm(r,m,'r',wrist,desired,pole)
        wrist=lerp(wrist,contact-Q['hand_r']@pad,(.786*lift)[:,None])
    # The straight bind is ill-conditioned at the elbow. Enter the reach
    # in local rotations so the natural hanging wrist survives the blend.
    fade=smooth(.014,.374,t)*smooth(1.248,.631,t)
    solved={k:v.copy() for k,v in Q.items()}
    for k in ('upperarm_r','lowerarm_r','hand_r'):
        parent=r.par[k]
        old=inv(rests[parent])@rests[k]
        new=inv(solved[parent])@solved[k]
        local=mix(old,new,fade)
        soft=rot(ease(rv(local),1.47))
        w=smooth(.282,.39,t)*smooth(.712,.61,t)
        Q[k]=Q[parent]@mix(soft,local,w)
    restore_hinge(r,Q,'r')
    m.P=r.fk(Q,hip)
    p=m.P['hand_r']+Q['hand_r']@pad
    err=mag(p-contact)*100.
    key=(t>=.4)&(t<=.6)
    m.metadata=dict(source='Rover bind / Rest and measured wheel rim',tip_cm=(pad[[0,2,1]]*100).tolist(),max_cm=round(max(err[key]),4),impact=[.4,.6])
    return m
def body(name='FerryRunner',folder='Flow'):return Rig(name,folder)
def inspect(r,m):
    q=check(r,m)
    print(m.clip,m.n,m.metadata)
    for v in q:
        print(v['limb'],v['side'],round(v['high'],2),round(v['tip'],2),v['bad'],v['skew'])
    d=[]
    for k in r.names:
        if k in ('root','pelvis'):continue
        a=inv(m.Q[r.par[k]])@m.Q[k]
        z=np.rad2deg(mag(rv(inv(a[:-1])@a[1:])))
        d.append((round(z.max(),2),k,z.argmax()))
    print(sorted(d,reverse=True)[:4])
    return q
def export():
    r=body()
    bank=[flick(r)]
    out=[]
    for m in bank:
        out.extend(inspect(r,m))
        assert m.metadata['max_cm']<.57
    assert not sum(k['bad']+k['skew'] for k in out)
    pack(r,bank,'Booth')
    write(out,'BoothJoints')
if __name__=='__main__':export()
