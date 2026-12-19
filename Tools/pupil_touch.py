"""Keep a sewn ball aloft under the willows. Resample the CMU kicks for
five different statures. Retain weight shift, arm and shoulder counter-
rotation, then solve a shorter, upturned touch on the real instep.
"""
from stride_jump import observed,jump_arms,PREFIX
from booth_motion import *
from scipy.ndimage import gaussian_filter1d as gaussian
from stride_studio import Studio,Image,ImageDraw
HIT=32
RADIUS=.094
N=74
# Centred round the rising foot, not the instant of maximum speed.
ROSTER={
    'Musician':('10_01',601,'10_05',307),
    'ReedGirl':('10_02',355,'10_06',412),
    'Traveller':('10_03',141,'11_01',409),
    'SilkDyer':('10_06',413,'10_02',355),
    'FerryRunner':('11_01',410,'10_01',601)}
def source(r,side):
    j=2 if side=='l' else 0
    name,at=ROSTER[r.name][j:j+2]
    # Centre the turn on the strike axis. The incoming optical records
    # contain a running approach which does not belong on the small court.
    p=stride_cmu.read(name).P['RightToeBase']
    axis=p[at+3]-p[at-12]
    ang=np.arctan2(axis[0],axis[2])
    v=np.arange(N+1)-HIT
    ids=PchipInterpolator([-32,-16,-5,0,8,20,42],[-47,-21,-6,0,7,19,49])(v)+at
    return observed(name,ids,side=='l',ang)

def silhouette(r,m,stance,active):
    t=m.time
    w=smooth(.0,.335,t)*smooth(1.18,.67,t)
    torsion=upper_body(r,stance,1,arm=False)
    jump_arms(r,stance,torsion,w*.27)
    Q=m.Q
    for k in ('pelvis','spine_01','spine_02','spine_03','clavicle_l','clavicle_r','neck_01','Head'):
        take=rot(ease(rv(torsion[k]),1.32))
        strength=.743 if k!='pelvis' else .586
        Q[k]=mix(Q[k],take,w*strength)
        if k=='Head' or k=='neck_01':Q[k]=Q[k]@turn(0,w*(.263 if k=='Head' else .154))
    for s,sign in SIGN.items():
        up=unit(torsion['upperarm_'+s]@r.delta['lowerarm_'+s])
        low=unit(torsion['lowerarm_'+s]@r.delta['hand_'+s])
        q=inv(m.Q['spine_03'])
        a=mul(q,up)
        a[:,0]=sign*np.clip(sign*a[:,0]+.181,.268,.898)
        a[:,1]=np.minimum(a[:,1],-.133)
        reach=mul(m.Q['spine_03'],unit(a))
        dest=reach*mag(r.delta['lowerarm_'+s])+low*mag(r.delta['hand_'+s])
        initial=Q['upperarm_'+s]@r.delta['lowerarm_'+s]+Q['lowerarm_'+s]@r.delta['hand_'+s]
        elbow(r,Q,s,ease(approach(initial,dest,w*.969),1.51),reach*.22,roll=-.061-.22*w)
        Q['hand_'+s]=Q['lowerarm_'+s]@turn(2,sign*(.123*w-.062))@turn(1,sign*.091*w)

def touch(r,active):
    sg=SIGN[active]
    m=gesture(r,'CloudLeft' if sg>0 else 'CloudRight',N)
    Q=m.Q
    raw=source(r,active)
    L=sum(lengths(r,active))
    t=m.time
    z=t-HIT/60.
    w=smooth(-.462,-.182,z)*smooth(.641,.194,z)
    silhouette(r,m,raw,active)
    hip=m.P['pelvis'].copy()
    # Balance over the planted foot. Echo the initial knee bend and
    # straighten into the contact before withdrawing from the ball.
    kick=track(z,(-.6,0,0),(-.32,.91,-.044),(-.18,1.,-.063),
               (.024,.847,.008),(.21,.891,.003),(.44,.376,-.051),(.70,0.,0.))
    hip[:,0]=lerp(hip[:,0],-sg*L*.104,kick[:,0])
    hip[:,2]+=L*kick[:,1]
    hip[:,1]+=L*kick[:,1]*.585
    supports={}
    for s,d in SIGN.items():
        foot,tip='foot_'+s,'ball_'+s
        home=m.P[foot][0]
        toes=m.Q[foot][0]
        if s!=active:
            ankle=home+np.zeros_like(hip)
            v=ankle-hip-Q['pelvis']@r.delta['thigh_'+s]
            limit=(sum(lengths(r,s))-.005)**2-v[:,0]**2-v[:,2]**2
            hip[:,1]=np.minimum(hip[:,1],hip[:,1]+v[:,1]+np.sqrt(np.maximum(.01,limit)))
            supports[s]=ankle
    for s,d in SIGN.items():
        foot,tip='foot_'+s,'ball_'+s
        u=hip+Q['pelvis']@r.delta['thigh_'+s]
        pole=np.tile(np.array([d*.174,-.025,1.]),(m.n,1))
        if s!=active:
            leg(r,Q,s,supports[s]-u,pole,.0016)
            continue
        anchor=m.P[foot][0]
        # A short foot arc. Use the recorded backswing and the lifted
        # knee, reduce horizontal speed and tip the boot up to pass.
        idx=0 if d==1 else 1
        shin=raw.P[PREFIX[idx]+'Foot']
        toe=raw.P[PREFIX[idx]+'ToeBase']
        values=np.c_[shin[:,2],shin[:,1]+raw.h]
        drive=track(z,(-.54,-.071,.06,.0),(-.315,-.175,.123,.153),
             (-.206,-.261,.192,.32),(-.106,.023,.183,.146),
             (-.027,.295,.242,-.077),(0.,.356,.32,-.196),
             (.062,.411,.413,-.245),(.128,.436,.468,-.125),
             (.251,.334,.379,.142),(.456,.039,.191,.254),(.7,-.05,.04,.0))
        fall=1.-np.exp(-(z/.113)**2)
        drive[:,:2]=approach(drive[:,:2],values,fall*.29)
        aim=np.c_[d*L*(.128+.063*np.cos(z*4.73)),drive[:,1]*L,drive[:,0]*L]
        angle=turn(1,d*.082)@turn(0,drive[:,2])
        Q[foot]=mix(Q[foot],angle,w)
        Q[tip]=Q[foot]
        target=approach(anchor,aim,w)
        first=target-u
        knee=unit(raw.P[PREFIX[idx]+'Leg']-raw.P[PREFIX[idx]+'UpLeg'])
        l=unit(raw.P[PREFIX[idx]+'Foot']-raw.P[PREFIX[idx]+'Leg'])
        toward=np.cross(unit(first),unit(np.cross(knee,l)))
        pole=unit(approach(pole,toward,w*.418))
        for j in range(3):
            leg(r,Q,s,target-u,pole,.0014)
            m.P=r.fk(Q,hip)
            low=r.skin(m,r.sock[s])[:,:,1].min(1)
            target[:,1]+=np.maximum(.0023+.054*w-low,0.)
    m.P=r.fk(Q,hip)
    foot='foot_'+active
    shell=r.skin(m,r.sock[active],frame=HIT)[0]
    # Project a point directly above the metatarsals. Drop the ball until
    # the first surface of the boot is tangent to its lower hemisphere.
    near=shell[shell[:,2]>np.quantile(shell[:,2],.835)]
    x=np.median(near[:,0]);z0=shell[:,2].max()-.009
    h=RADIUS**2-(shell[:,0]-x)**2-(shell[:,2]-z0)**2
    y=shell[:,1]+np.sqrt(np.maximum(0.,h))
    idx=int(np.argmax(np.where(h>=0.,y,-np.inf)))
    center=np.array([x,y[idx],z0])
    offset=Q[foot][HIT].T@(shell[idx]-m.P[foot][HIT])
    lower=min(float(r.skin(m,r.sock[s])[:,:,1].min()) for s in SIDES)
    m.metadata=dict(**raw.meta,impact=HIT/60.,radius_cm=9.4,boot=active,
                    point_cm=(center[[0,2,1]]*100.).round(5).tolist(),
                    edge_cm=(offset[[0,2,1]]*100.).round(5).tolist(),low_cm=round(lower*100.,4))
    from stride_ease import gentle
    return gentle(r,m,[True],2.745)

def build():
    contacts=[];audit=[]
    for name in ROSTER:
        child=name!='FerryRunner'
        bank='Courtyard' if child else 'Clatter'
        r=Rig(name,'SmallFlow' if child else 'Flow')
        moves=[touch(r,s) for s in SIDES]
        check_actor=[]
        for m in moves:
            rows=check(r,m)
            assert not any(q['bad'] or q['skew'] for q in rows)
            assert m.metadata['low_cm']>-.065
            info=m.metadata
            check_actor.extend(info['point_cm']+info['edge_cm'])
            audit+=rows
            other='l' if info['boot']=='r' else 'r'
            base=r.skin(m,r.sock[other])[:,:,1].min(1)
            print(name,m.clip,'support',np.round(np.percentile(base,[0,50,100])*100,3))
            assert abs(base).max()<.008
        contacts.append(check_actor)
        pack(r,moves,bank)
    data=dict(radius=RADIUS*100,hz=60.,at=HIT,end=N,order=list(ROSTER),points=contacts)
    (ROOT/'Content/River/Data/Courtyard.json').write_text(json.dumps(data,indent=1)+'\n')
    write(audit,'CourtyardJoints')
if __name__=='__main__':build()
