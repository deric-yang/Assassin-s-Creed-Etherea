"""Three linked jian forms from the CC0 Quaternius UAL 2 bank.
All vectors in glTF basis (left, up, forward). Root travel lives on the
collision capsule, not in the pelvis, so walls can stop the lunge.
"""
from stride_fit import *
from stride_export import pack
from stride_audit import check
import weave_motion as wm
from scipy.interpolate import PchipInterpolator
from scipy.spatial.transform import RotationSpline
GRIP=np.array([-.0724,-.015,-.0053])
HILT=np.array([-.178,-.202,.247]) # overwritten by harness() below
FOCUS=ROOT/'QA/NightHeron'
@lru_cache(5)
def read(name):
    S,F,idx,t=wm.reference('Sword_'+name)
    return (S,F,idx)
def reference(seq):
    full=np.arange(0,1+max(seq)+1.e-5)
    data={}
    # Frame-by-frame mapping of the combo and its two matching exits.
    for name,(start,end) in [('Regular_Combo',(0,90)),('Regular_A_Rec',(91,120)),('Regular_B_Rec',(121,152))]:
        S,F,ids=read(name)
        for frame in range(start,end+1):
            data[frame]=F[frame-start]
    frames=np.stack([data[int(i)] for i in seq])
    return S,frames,ids
def ramp(samples,n):
    nodes=np.asarray(samples)
    return PchipInterpolator(nodes[:,0],nodes[:,1])(np.arange(n))
def curves(f,anchors):
    x,y=zip(*anchors)
    return PchipInterpolator(x,y)(np.clip(f,x[0],x[-1]))
def raw(r,seq,keys):
    S,F,idx=reference(seq)
    frame=ramp(keys,keys[-1][0]+1)
    t=np.arange(len(F))
    P,Q={},{}
    for k in r.names:
        i=idx[k]
        P[k]=CubicSpline(t,F[:,i,:3,3])(frame)
        q=F[:,i,:3,:3]@S[i,:3,:3].T
        Q[k]=RotationSpline(t,R.from_matrix(q))(frame).as_matrix()
    return frame,P,Q,S,idx
def arm(r,Q,s,u,v,hand,original):
    sig=SIGN[s]
    u=unit(u);v=unit(v)
    # Keep the hinge defined through the almost-straight follow through.
    ang=np.arccos(np.clip((u*v).sum(1),-1.,1.))
    f=smooth(.04,.46,ang)
    ref=original@(-sig*Y)
    pole=unit(lerp(ref,unit(np.cross(u,v)),(.81*f)[:,None]))
    pole=unit(pole-u*(pole*u).sum(1)[:,None])
    ang=np.clip(ang,.103,2.37)
    v=u*np.cos(ang[:,None])+np.cross(pole,u)*np.sin(ang[:,None])
    flex_arm(r,Q,s,u,v)
    # Twist the forearm around its own axis. The wrist is then free to
    # guide the edge without carrying a half turn by itself.
    key='lowerarm_'+s
    tangent=sig*X
    curl=between(hand@tangent,v)@hand
    maxFlex=.904 if s=='r' else .668
    offset=rv(inv(curl)@hand)
    angle=mag(offset)
    hand=curl@rot(offset*np.minimum(1.,maxFlex/np.maximum(angle,1.e-6))[:,None])
    swivel=between(curl@unit(r.delta['hand_'+s]),v)@curl
    phase=np.unwrap(np.arctan2(((np.cross(Q[key]@Z,swivel@Z))*v).sum(1),((Q[key]@Z)*(swivel@Z)).sum(1)))
    phase-=2.*np.pi*round(phase.mean()/(2.*np.pi))
    Q[key]=rot(v*phase[:,None]*.835)@Q[key]
    Q['hand_'+s]=hand
def hinge(r,Q,s,u,v,hand):
    flex_arm(r,Q,s,u,v)
    arm(r,Q,s,u,v,hand,Q['upperarm_'+s])
def leg_from_source(r,Q,s,a,b,relative,localToe=None):
    # Retain the side of the source knee. A spin can take it through
    # the rear hemisphere in world coordinates.
    mid=unit(a+b)
    pole=unit(a-mid*(a*mid).sum(1)[:,None])
    leg(r,Q,s,relative,pole,.0031)
def bundle(r,name,Q,hip,travel,origin):
    n=len(hip)
    return Note(clip=name,Q=Q,P=r.fk(Q,hip),t=(n-1)/60.,time=np.arange(n)/60.,n=n,
                travel=travel,metadata=dict(source=origin,license='CC0-1.0'))
def guide(r,h,seq,keys,steps,name):
    frame,P,D,S,idx=raw(r,seq,keys)
    Q={k:v.copy() for k,v in D.items()}
    track=curves(frame,steps)
    alpha=(smooth(.0,5.,frame) if name=='CutA' else smooth(0.,4.,frame)*0.+1.)
    hip=P['pelvis'].copy()
    hip[:,1]=.983+(hip[:,1]-.918)*.971
    hip[:,2]+=.036
    # The third cut lifts the rear foot before the landing.
    for s in SIDES:
        def diff(k,j):return P[k+'_'+s]-P[j+'_'+s]
        def bind(k,j):return S[idx[k+'_'+s],:3,3]-S[idx[j+'_'+s],:3,3]
        chest=D['clavicle_'+s]
        Q['clavicle_'+s]=chest@between(r.delta['upperarm_'+s],bind('upperarm','clavicle'))
        u=diff('lowerarm','upperarm');v=diff('hand','lowerarm')
        arm(r,Q,s,u,v,D['hand_'+s],D['upperarm_'+s])
        heel=D['foot_'+s]
        toe=D['ball_'+s]
        # Correct the difference in outward toe angle between the source
        # mannequin and the new boots, without levelling a raised heel.
        x=r.delta['ball_'+s].copy();x[1]=0.
        y=bind('ball','foot');y[1]=0.
        corr=between(x,y)
        Q['foot_'+s]=heel@corr
        Q['ball_'+s]=toe@corr
    p=r.fk(Q,hip)
    ground={}
    for s in SIDES:
        foot='foot_'+s
        a=P['calf_'+s]-P['thigh_'+s];b=P[foot]-P['calf_'+s]
        rel=mul(D['foot_'+s],np.broadcast_to([0.,-.102,0.],a.shape))
        pad=rel.copy()
        heel=P[foot][:,1]+rel[:,1]
        tip=P['ball_'+s][:,1]-.015
        lift=np.maximum(0.,np.minimum(heel,tip)-.015)
        target=P[foot].copy()
        target[:,0]*=.943
        target[:,2]*=.936
        target[:,2]+=.017
        target[:,1]=.079+lift
        # The ground contacts in the source were authored in place. Lock
        # their longitudinal displacement while the capsule catches up.
        scopes={
         'CutA':{'l':[(0,20,.194,.77),(26.4,42,.194+track[-1],.63)],
                 'r':[(5.8,25,None,.86)]},
         'CutB':{'l':[(35,47,None,.41)],'r':[(0,30,None,.85)]},
         'CutC':{'l':[(16,38,None,.72)],'r':[(0,7,None,.63),(38,61,None,.56)]}
        }
        for lo,hi,dest,w in scopes[name][s]:
            near=smooth(lo-2.,lo+1.7,frame)*smooth(hi+2.,hi-1.4,frame)
            if lo==0:near*=smooth(0.,3.,frame)
            if dest is None:dest=np.median((target[:,2]+track)[(frame>=lo)&(frame<=hi)])
            target[:,2]+=np.clip(dest-track-target[:,2],-.12,.12)*near*w
        ground[s]=(a,b,target,lift)
    for it in range(3):
        low=[]
        p=r.fk(Q,hip)
        for s in SIDES:
            a,b,goal,lift=ground[s]
            leg_from_source(r,Q,s,a,b,goal-p['thigh_'+s])
        p=r.fk(Q,hip);m=Note(P=p,Q=Q)
        for s in SIDES:
            a,b,goal,lift=ground[s]
            floor=h.skin(m,h.sock[s])[:,:,1].min(1)
            tilt=lift+.001-floor
            low.append(tilt)
            move=goal-p['foot_'+s]
            goal[:,1]+=tilt*.89-np.maximum(0.,-move[:,1])
        hip[:,1]+=gf(np.maximum.reduce(low),.65)*(.44 if it==0 else .25)
    m=bundle(r,name,Q,hip,track,'Quaternius UAL2 Sword_Regular_Combo'+{'CutA':' + A_Rec','CutB':' + B_Rec','CutC':''}[name])
    adjust_ground(h,m)
    return m
def adjust_ground(h,m):
    clearance=np.minimum.reduce([h.skin(m,h.sock[s])[:,:,1].min(1) for s in SIDES])
    # Retain periods with both feet airborne. Filter the offset, not the jump.
    gap=np.maximum(0.,.0006-clearance)-np.maximum(0.,np.minimum(clearance-.001,.025))
    if m.clip=='CutC':
        air=smooth(9.,14.,np.arange(m.n))*smooth(39.,33.,np.arange(m.n))
        gap*=1.-air
    gap=gf(gap,.62)
    for key in m.P:
        if key!='root':m.P[key][:,1]+=gap
def splice(r,start,end,frames=4,entrance=True):
    # Match the first sample exactly so chain transitions have no pose pop.
    frame=np.arange(end.n)
    w=smooth(0,frames,frame)
    for k,q in end.Q.items():
        q[:]=mix(start.Q[k][-1],q,w)
    end.P=r.fk(end.Q,lerp(start.P['pelvis'][-1],end.P['pelvis'],w[:,None]))
def poses(r,h):
    a=guide(r,h,[*range(14),*range(92,121)],
        [(0,0),(10,5),(13,6),(17,7),(21,8),(25,9),(34,13),(46,22),(58,31),(70,42)],
        [(0,0.),(2,.112),(5,.517),(8,.721),(11,.785),(14,.785),(24,.862),(30,.968),(42,.98)],'CutA')
    b=guide(r,h,[*range(13,30),*range(122,153)],
        [(0,0),(8,5),(13,7),(18,8),(24,9),(28,10),(38,16),(51,26),(66,37),(77,47)],
        [(0,0.),(6,0.),(10,.042),(16,.084),(24,.086),(32,.172),(40,.313),(47,.324)],'CutB')
    c=guide(r,h,[*range(29,91)],
        [(0,0),(9,5),(17,8),(27,14),(32,16),(36,17),(41,18),(45,19),(50,21),(62,30),(76,40),(94,61)],
        [(0,0.),(4,.0),(7,.091),(11,.334),(16,.609),(20,.868),(23,.926),(33,.926),(41,.969),(61,.99)],'CutC')
    soles(r,h,a)
    for start,end,link in [(a,b,34),(b,c,38)]:
        prior=Note(Q={k:v[:link+1] for k,v in start.Q.items()},P={'pelvis':start.P['pelvis'][:link+1]})
        splice(r,prior,end,4)
        soles(r,h,end,start,link)
    return [a,b,c]

# Foot plants are in ground space. A small pivot at the metatarsals keeps
# the toe on the floor as an ankle turns out before the next step.
def soles(r,h,m,previous=None,link=0):
    travel=m.travel
    f=np.arange(m.n);q=m.Q;p=m.P
    base=p['pelvis'].copy()
    aim={}
    for s in SIDES:
        hip=p['thigh_'+s]
        knee=p['calf_'+s]
        foot=p['foot_'+s]
        sole=h.skin(m,h.sock[s])
        lifted=sole[:,:,1].min(1)
        shoe=p['ball_'+s]-foot+q['ball_'+s]@np.array([0.,-.037,.002])
        pos=foot+travel[:,None]*Z
        if previous:
            off=previous.P['foot_'+s][link]
            origin=previous.P['ball_'+s][link]+previous.Q['ball_'+s][link]@np.array([0.,-.037,.002])
        else:
            off=pos[0].copy();origin=off+shoe[0]
        hold=origin-shoe
        def step(a,b):return smooth(a,b,f)[:,None]
        def lift(a,b,height):
            u=np.clip((f-a)/(b-a),0.,1.)
            return height*np.sin(u*np.pi)**2
        def rest():return (m.travel[-1]+r.read('Rest').P['foot_'+s][0,2])*Z
        if m.clip=='CutA' and s=='r':
            # The right foot was glued to the floor during the advance.
            front=np.array([-.194,0.,.91])
            rel=lerp(off,front,step(1.,12.))
            rel=lerp(rel,pos[-1],step(49,66))
            height=lift(0,13,.158)+lift(49,66,.063)
        elif m.clip=='CutA':
            end=pos[-1]
            # Midfoot weight transfers to the tip then the heel again.
            intent=lerp(hold,off,step(9,20))
            rel=lerp(intent,end,step(38,55))
            height=lift(38,56,.118)
        elif m.clip=='CutB' and s=='l':
            rel=lerp(off,hold,step(7,24))
            rel=lerp(rel,pos[-1],step(50,70))
            height=lift(49,70,.124)
        elif m.clip=='CutB':
            rel=lerp(off,pos[-1],step(62,76))
            height=lift(62,76,.05)
        elif s=='l':
            front=np.array([-.013,0.,1.197])
            rel=lerp(hold,pos,step(5,11))
            rel=lerp(rel,front,step(24,35))
            rel=lerp(rel,pos[-1],step(73,87))
            height=lifted*smooth(4,10,f)*smooth(35,30,f)+lift(73,87,.083)
        else:
            front=pos[50]+shoe[50]-shoe
            rel=lerp(off,pos,step(12,21))
            rel=lerp(rel,front,step(27,38))
            rel=lerp(rel,pos[-1],step(60,77))
            height=lifted*smooth(13,19,f)*smooth(39,31,f)+lift(60,77,.106)
        rel[:,1]=foot[:,1]-lifted+height+.0016
        local=rel-travel[:,None]*Z
        pole=knee-hip
        axis=unit(foot-hip)
        pole=unit(pole-axis*(axis*pole).sum(1)[:,None])
        aim[s]=(local,pole,hip-base)
    # Correct for the longer legs without stretching any bone or reversing
    # a joint. Ease a pelvis drop into a contact transition if needed.
    fall=0.
    for s,(local,pole,extra) in aim.items():
        reach=sum(lengths(r,s))-.004
        d=base+extra-local
        available=np.sqrt(np.maximum(.004,reach*reach-d[:,0]**2-d[:,2]**2))
        fall=np.maximum(fall,d[:,1]-available)
    base[:,1]-=np.minimum(.071,np.maximum(fall*.89,gf(fall,1.)))
    for s,(local,pole,extra) in aim.items():
        leg(r,q,s,local-base-extra,pole,.003)
    m.P=r.fk(q,base)
    return m

# The two open back clips release sideways. A fixed diagonal scabbard longer
# than the arm could not be drawn in one motion.
SLING=np.array([-.17,.296,-.199])
AXIS=unit(np.array([.417,-.909,.022]))
def poses_ready(r,h,ms):
    a=ms[0];N=127;f=np.arange(N)
    t=2*np.pi*f/(N-1);weight=np.sin(t)
    q={k:np.repeat(v[:1],N,axis=0) for k,v in a.Q.items()}
    for k,delta in [('spine_02',.011),('spine_03',.023),('neck_01',.014),('Head',.006)]:
        q[k]=q[k]@turn(0,delta*weight)
    # Long enough limbs for a low guard. The lead edge is outboard of the knee.
    u=unit(np.stack([-.641+.028*weight,-1.+.03*weight,-.194+.021*weight],1))
    v=unit(np.stack([-.127+.046*weight,-1.+.04*weight,.416+.062*np.cos(t)],1))
    blade=unit(np.stack([-.215+.031*np.cos(t),-.581-.027*weight,1.+.063*weight],1))
    hand=rotation(Z,-X,blade,v)
    hinge(r,q,'r',u,v,hand)
    hip=np.repeat(a.P['pelvis'][:1],N,axis=0)
    m=bundle(r,'Watch',q,hip,np.zeros(N),'Quaternius UAL2 Sword_Regular_Combo and custom low guard')
    n=10
    for seq in ms:
        w=smooth(0.,1.,np.linspace(0.,1.,n))
        for k,v in seq.Q.items():
            v[-n:]=mix(v[-n:],q[k][0],w)
        seq.P['pelvis'][-n:]=lerp(seq.P['pelvis'][-n:],hip[0],w[:,None])
        seq.P=r.fk(seq.Q,seq.P['pelvis'])
    # Match the first wind-up to the last frame of the preceding hold.
    splice(r,m,a,8)
    return m
def grasp(r,ready):
    idle=r.read('Rest')
    n=38;f=np.arange(n);blend=smooth(.0,32.,f)
    q={k:mix(idle.Q[k][0],v[0],blend) for k,v in ready.Q.items()}
    pelvis=lerp(idle.P['pelvis'][0],ready.P['pelvis'][0],blend[:,None])
    R0=q['spine_03'];Q=R0[13]
    pos=r.fk(q,pelvis)
    b=pos['upperarm_r']
    grasp=pos['spine_03'][13]+Q@SLING
    axis=Q@AXIS
    dest=ready.P['hand_r'][0]+ready.Q['hand_r'][0]@GRIP
    origin=pos['hand_r'][0]+q['hand_r'][0]@GRIP
    goal=CubicSpline([0,4,8,13,17,22,28,33,37],
       [origin,[-.407,1.095,.129],[-.379,1.566,.092],grasp,grasp+[-.182,.154,.024],[-.63,1.581,.014],[-.589,1.283,.143],[-.416,.986,.096],dest],bc_type='clamped')(f)
    blade=unit(CubicSpline([0,4,8,13,17,22,28,33,37],
       [q['hand_r'][0]@Z,[-.75,.316,.53],[-.55,-.634,-.41],axis,[.278,-.651,-.49],[-.316,-.888,-.52],[-.937,-.601,.144],[-.572,-.629,.768],ready.Q['hand_r'][0]@Z],
       bc_type='clamped')(f))
    # The index side passes over the shoulder. Solve elbow first, then align
    # the palm with the blade and compensate for its offset from the wrist.
    pole=unit(CubicSpline([0,6,12,17,24,31,37],[
       [-.27,-.06,-.984],[-.78,-1.,.13],[-1.,.41,.97],[-.17,.72,1.],[-.67,-.3,-.46],[-.28,-.18,-.95],[-.22,.12,-.96]])(f))
    # Iterated rather than stretching the wrist to fit a physical prop.
    wrist=goal.copy()
    for i in range(7):
        first,second,normal=solve(mag(r.delta['lowerarm_r']),mag(r.delta['hand_r']),wrist-b,pole,.0042)
        axis2=unit(second)
        guide=unit(axis2-blade*(blade*axis2).sum(1)[:,None])
        hand=rotation(Z,-X,blade,guide)
        wrist=goal-hand@GRIP
    flex_arm(r,q,'r',first,second)
    curl=between(hand@unit(r.delta['hand_r']),unit(second))@hand
    q['lowerarm_r']=curl
    q['hand_r']=hand
    for k in ('upperarm_r','lowerarm_r','hand_r'):
        q[k]=mix(idle.Q[k][0],q[k],smooth(0.,7.,f))
        q[k]=mix(q[k],ready.Q[k][0],smooth(29.,37.,f))
    # One short step into guard instead of a stationary slide.
    p=r.fk(q,pelvis)
    for s in SIDES:
        a=idle.P['foot_'+s][0];d=ready.P['foot_'+s][0]
        step=smooth(1.,19.,f) if s=='l' else smooth(16.,35.,f)
        lift=np.sin(step*np.pi)
        target=lerp(a,d,step[:,None])+.079*Y*lift[:,None]
        for k in ('foot_'+s,'ball_'+s):
            q[k]=mix(idle.Q[k][0],ready.Q[k][0],step)
        pole=p['calf_'+s]-p['thigh_'+s]
        leg(r,q,s,target-p['thigh_'+s],pole,.003)
    m=bundle(r,'Draw',q,pelvis,np.zeros(n),'Original open-clip draw and re-sling')
    from heron_draw import attain
    return attain(r,m,idle,ready,GRIP,goal,blade)

def main():
    wm.LIBRARY=wm.load_motion()
    r=Rig('FerryRunner','Flow')
    h=Rig('NightHeron','Flow')
    cuts=poses(r,h)
    ready=poses_ready(r,h,cuts)
    draw=grasp(r,ready)
    k=13
    sheath=inv(draw.Q['spine_03'][k])@draw.Q['hand_r'][k]
    ms=cuts+[ready,draw]
    from heron_low import incline
    ms.extend(incline(r,cuts))
    out={}
    checks=[]
    for m,link,window in zip(ms,[34,38,94,0,13,34,38,94],[(12,25),(13,29),(29,53),(0,0),(0,0),(12,25),(13,29),(29,53)]):
        name=m.clip
        metrics=check(r,m)
        for row in metrics:
            assert row['bad']==0 and row['skew']==0,(m.clip,row)
        checks.extend(metrics)
        out[name]=dict(frames=m.n,join=link,live=list(window),reach=[round(float(i*100.),4) for i in m.travel])
    p=ROOT/'Content/River/Data/Steel.json'
    def basis(x):return [round(float(t),7) for t in x[[0,2,1]]]
    out['belt']=dict(grip=basis(GRIP*100.),place=basis(SLING*100.),edge=basis(sheath@X),direction=basis(sheath@Z))
    p.write_text(json.dumps(out,indent=1))
    peaks,receipt=pack(r,ms,'Steel')
    for m in ms:
        peak=max(i['delta_deg'] for i in peaks if i['clip']==m.clip)
        assert peak<31.,(m.clip,peak)
        print(m.clip,m.n,peak)
    (FOCUS/'BladeAngles.json').write_text(json.dumps(checks,indent=2))
    print(out['belt'])
if __name__=='__main__':main()
