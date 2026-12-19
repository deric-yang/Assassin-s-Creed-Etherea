"""Tread cycles from CMU 114_09. Express the body in the actor's ramp
frame. The UE foot solver supplies each actual riser and tread boundary."""
from stride_fit import *
from stride_audit import check,write
from stride_export import pack
import sys

@lru_cache(8)
def riser(grade,n=60):
    c=chart('114_09')
    # The second climb and the first descent are both alternating, with the
    # same left foot in the centre of the middle support. Frame numbers
    # below are indices in the original 120 Hz capture.
    if grade>0:
        centre,period=1377.,211.
    else:
        centre,period=994.,197.
    idx=np.arange(int(centre-period*.73),int(centre+period*.735))
    u=(idx-centre)/period
    w=np.exp(-np.square(u/.56))
    basis=np.stack([np.ones(len(u)),u],1)
    line=np.linalg.lstsq(basis*w[:,None],c.P['Hips'][idx]*w[:,None],rcond=None)[0]
    forward=line[1].copy()
    forward[1]=0.
    speed=mag(forward)*c.fps/period
    axis=yaw(-np.arctan2(forward[0],forward[2]))
    origin=basis@line
    origin[:,1]-=1.
    bones={'Hips','Spine','Spine1','Spine2','Spine3','Neck','Head','Neck1'}
    project={k:mul(axis,p[idx]-origin) for k,p in c.P.items()}
    fit=window(u,n,8,.667)
    P={k:fit@np.vstack((v,project[mirror(k)]*[-1.,1.,1.])) for k,v in project.items()}
    Q={}
    for k in bones & set(c.Q):
        a=rv(axis@c.Q[k][idx])
        assert mag(a).max()<2.37,(k,mag(a).max())
        Q[k]=rot(fit@np.vstack((a,a*[1.,-1.,-1.])))
    leg=sum(mag(P['Left'+b]-P['Left'+a]).mean() for a,b in (('UpLeg','Leg'),('Leg','Foot')))
    return Note(P=P,Q=Q,key='114_09',n=n,centre=centre,period=period,duration=period/c.fps,
                source_fps=c.fps,speed=speed,frames=(int(idx[0]),int(idx[-1])),leg=leg,x=np.arange(n)/n,grade=line[1,1]/mag(forward))

def orient(r,t,swift,up):
    # CMU 114 and 35 have very different standing calibrations. Apply
    # the relative pitch excursion around the courier's habitual posture.
    gait=take('35_18' if swift else '35_01',t.n)
    pose=deepcopy(t)
    shift=[.071,.119,.082,.106,.103,.122] if up else [-.033,-.038,-.011,.012,.103,.209]
    for k,a in zip(('Hips','Spine','Spine1','Spine2','Neck','Head'),shift):
        u=rv(t.Q[k]);v=rv(gait.Q[k])
        u=u-u.mean(0)+v.mean(0)+np.array([a,0.,0.])
        pose.Q[k]=rot(lerp(u,v,.456 if swift else .284))
    # Under speed, the quicker arm cycle comes from the running take.
    rig=upper_body(r,pose,int(swift))
    action=upper_body(r,gait,int(swift))
    for k in rig:
        if k.startswith(('clavicle','upperarm','lowerarm','hand')):
            rig[k]=mix(rig[k],action[k],.738 if swift else .256)
    return rig

def arc(r,Q,t,s,swift,up,stride):
    side='Left' if s=='l' else 'Right'
    v=phase(t,s)
    n=t.n
    centre=np.argmin(abs(v))
    since=np.where(v<-.27,v+1,v)
    sg=SIGN[s]
    src=t.P[side+'Foot']
    toes=t.P[side+'ToeBaseEnd']
    # Start each transfer at heel lift. Set down the heel first uphill,
    # the forefoot downhill. Keep the captured ankle roll through flight.
    source=toes-src
    pitch=np.unwrap(np.arctan2(-source[:,1],source[:,2]))
    pitch-=np.median(pitch[abs(v)<.047])
    pitch=gf(pitch,t.n*.02,mode='wrap')
    pitch*=smooth(.019,.185,abs(v))
    if swift:
        behind=smooth(.026,.212,since)*smooth(.516,.286,since)
        pitch+=behind*(.493 if up else .217)
    pitch=np.clip(pitch,-.253,1.27)
    roll=np.clip((src[:,0]-t.P[side+'Leg'][:,0])*.688,-.089,.089)*smooth(.126,.281,abs(v))
    a=yaw(sg*(.052 if swift else .075))@turn(2,roll)
    q=a@turn(0,pitch)@yaw(-skews(r,s))
    Q['foot_'+s]=q
    joint=r.delta['ball_'+s]
    flex=np.maximum(.0,pitch-.088)*smooth(.374,.249,v)*smooth(.03,.164,v)*.467*smooth(.046,.127,mag(joint))
    Q['ball_'+s]=a@turn(0,pitch-flex)@yaw(-skews(r,s))
    dx=r.v[r.sock[s]]-r.P['foot_'+s]
    toe_weight=r.weight(['ball_'+s])[r.sock[s]]
    rotated=dx@inv(q)
    rotated+=((dx-joint)@inv(Q['ball_'+s]-q))*toe_weight[None,:,None]
    zero=-rotated[:,:,1].min(1)
    span=fix_track(rotated,centre,stride)
    # The longitudinal trajectory is fitted in ramp space, with an exact
    # equality interval for the rolling shoe while it carries weight.
    start,end=(-.139,.142) if swift else (-.221,.219)
    gap=np.maximum(start-v,v-end)
    fore=(.014 if up else -.047)+(.013 if swift else .0)
    contact=span+np.array([sg*(.051 if swift else .067),.0,fore])
    travel=src.copy()
    travel[:,0]=sg*np.clip(.068+sg*.562*(src[:,0]-src[:,0].mean()),.041,.115)
    travel[:,2]*=.926*stride/(t.speed*t.duration)
    travel[:,2]+=(fore-src[centre,2]*stride/(t.speed*t.duration))*.218
    travel[:,2]=np.clip(travel[:,2],-.411,.393)
    # Measure swing height perpendicular to the take's ramp and subtract
    # the distance from the moving ankle to its actual toe / heel contact.
    dy=src[:,1]-src[:,2]*t.grade-zero
    dh=dy-np.median(dy[abs(v)<.064])
    dh=gf(np.maximum(.0,dh),n*.024,mode='wrap')
    shape=smooth(-.011,.151 if swift else .137,gap)
    raw=dh/dh.max()
    clearance=shape*((.157 if up else .143) if swift else (.121 if up else .106))*(.51+.49*raw)
    fixed=(clearance<.016)
    fixed|=(np.roll(fixed,1)|np.roll(fixed,-1))&(clearance<.028)
    goal=ease_arc(travel,fixed,contact,n*.049)
    goal[:,1]=zero+.0016+clearance
    L=sum(lengths(r,s))
    # Extra headroom when the rear leg has to clear a second tread.
    reach=np.maximum(.0,abs(goal[:,2])-.151)
    if swift:goal[:,1]+=np.where(v>.0,reach*.239,.0)*shape
    clearance=goal[:,1]-zero-.0016
    return Note(goal=goal,centre=centre,clearance=clearance,limit=L,lock=fixed.astype(float))

def build(r,up,swift):
    n=38 if swift else 48
    stride=1.68 if swift else .84
    t=riser(1 if up else -1,n)
    Q=orient(r,t,swift,up)
    plans={s:arc(r,Q,t,s,swift,up,stride) for s in SIDES}
    name=('Rush' if swift else 'Step')+('Above' if up else 'Below')
    # Bake nominal flat support. In UE the measured floor under each boot
    # replaces this surface before the knee solve, also at partial stairs.
    h=deepcopy(t)
    h.P['Hips']=(h.P['Hips']-h.P['Hips'].mean(0))*[.806,.63,.68]
    for itr in range(3):
        hip=hip_curve(r,Q,h,plans,1 if swift else 0)
        hip[:,1]-=.043 if swift else .026
        hip[:,2]+=.02 if up else -.011
        for s,b in plans.items():
            root=hip+Q['pelvis']@r.delta['thigh_'+s]
            src='Left' if s=='l' else 'Right'
            a=t.P[src+'Leg']-t.P[src+'UpLeg'];c=t.P[src+'Foot']-t.P[src+'Leg']
            hint=unit(np.cross(b.goal-root,unit(np.cross(a,c))))
            line=np.array([SIGN[s]*.134,0.,1.])+.33*hint
            leg(r,Q,s,b.goal-root,line)
        P=r.fk(Q,hip)
        m=Note(n=n,P=P,Q=Q,time=t.x*n/FPS,t=n/FPS,clip=name,take=t,speed=stride*FPS/n)
        if itr>=2:break
        for s,b in plans.items():
            pts=r.skin(m,r.sock[s])
            low=np.min(pts[:,:,1],axis=1)
            err=fix_track(pts,b.centre,stride)
            corr=err*b.lock[:,None]
            corr[:,1]=.0016+b.clearance-low
            b.goal+=np.clip(corr,-.026,.026)
    m.metadata=dict(source_grade=round(t.grade,6),tread=.42,rise=.16,distance=stride,arm_take='35_18' if swift else '35_01')
    for d in (P,Q):
        for k,v in d.items():
            assert len(v)==n and np.isfinite(v).all()
            d[k]=np.concatenate([v,v[:1]],0)
    m.time=np.arange(n+1)/FPS
    m.n=n+1
    return m

def main():
    r=Rig('FerryRunner','Flow')
    seq=[build(r,i,j) for i in [True,False] for j in [False,True]]
    rows=[]
    for m in seq:
        data=check(r,m)
        rows.extend(data)
        peaks=[]
        for b in r.names:
            if b in ('root','pelvis'):continue
            a=inv(m.Q[r.par[b]])@m.Q[b]
            v=np.rad2deg(mag(rv(inv(a[:-1])@a[1:])))
            peaks.append((round(v.max()*60),b,v.argmax()))
        print(m.clip,'peak dps',max(peaks),'max bend',*[round(q['high'],2) for q in data])
    write(rows,'TreadJoints')
    assert all(q['bad']==q['skew']==0 for q in rows)
    pack(r,seq,'Risers')
if __name__=='__main__':main()
