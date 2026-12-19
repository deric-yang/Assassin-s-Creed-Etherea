"""Re-articulate legacy actions on the river cast.
Hand trajectories, interaction beats, head acting, off-ground timing and
seated heights are addressed separately from the hinge reconstruction.
"""
from stride_fit import *
from stride_audit import moves,check,write
def ease(d,f,loop=False):
    return gf(d,f,axis=0,mode='wrap' if loop else 'nearest')
def wrap(q):return (q+np.pi)%(2*np.pi)-np.pi
def lim_q(q,limit):
    q=rv(q)
    return rot(unit(q)*np.minimum(limit,mag(q))[...,None])
def anatomical_hand(r,Q,s,target,allow=1.,lock=False):
    # Put long-axis rotation into the forearm and leave only the two
    # wrist axes at the hand. Some grips require palm-up supination.
    h='hand_'+s;f='lowerarm_'+s
    base=Q[f]
    relative=inv(base)@target
    axis=unit(r.delta[h])
    # Project unit quaternions onto the twist subspace and unwrap in time.
    q=R.from_matrix(relative).as_quat()
    angles=np.unwrap(wrap(2.*np.arctan2(q[:,:3]@axis,q[:,3])))
    angles-=np.pi*2.*np.round(np.median(angles)/(np.pi*2.))
    twist=ease(np.clip(angles,-1.525,1.525),1.33)
    T=rot(twist[:,None]*axis)
    Q[f]=base@T
    swing=lim_q(inv(T)@relative,.785*allow)
    if lock:
        # The wrist still has to obey the same anatomical limit. Do not
        # interpolate a half-turn through a clamped grip.
        swing=rot(ease(rv(swing),.75))
    else:swing=rot(ease(rv(swing),1.65))
    Q[h]=Q[f]@swing
def elbow(r,Q,s,aim,reference=None,hold=None,allow=.83,lock=False,roll=.051):
    sg=SIGN[s]
    d=unit(aim)
    chest=Q['spine_03']
    ray=mul(inv(chest),d)
    # Gravity lowers the elbow on reaches. As the arm drops to the side
    # the crook points behind and the thumb returns to the front.
    natural=np.array([sg*.478,-.634,-.583])+np.cross(ray,-X)*.762
    natural=mul(chest,natural)
    natural=unit(natural-d*(natural*d).sum(1)[:,None])
    if reference is not None:
        original=reference-(reference*d).sum(1)[:,None]*d
        validity=(natural*unit(original)).sum(1)
        w=smooth(-.65,.47,validity)*smooth(.016,.097,mag(original))*.835
        pole=approach(natural,unit(original),w)
    else:pole=natural
    pole=unit(ease(pole,1.06))
    a=mag(r.delta['lowerarm_'+s]);b=mag(r.delta['hand_'+s])
    # Avoid crushed wrist and elbow singularities. 145 deg maximum bend.
    close=np.sqrt(a*a+b*b+2*a*b*np.cos(np.deg2rad(145.)))
    goal=d*np.maximum(close,mag(aim))[:,None]
    up,down,plane=solve(a,b,goal,pole,.0031)
    flex_arm(r,Q,s,up,down,0. if hold is not None else roll,.042,-.027,-plane)
    if hold is not None:anatomical_hand(r,Q,s,hold,allow,lock)
def map_legs(r,o,m,Q,hip,hero):
    for s in SIDES:
        sg=SIGN[s]
        th='thigh_'+s;calf='calf_'+s;foot='foot_'+s;toe='ball_'+s
        a=m.P[calf]-m.P[th];b=m.P[foot]-m.P[calf]
        full=unit(a+b);pelvis=Q['pelvis']
        side=pelvis@X
        # Preserve knee direction even in a full roll. At extension the
        # old angle is ill-conditioned, fade towards the hip's pole.
        natural=unit(np.cross(full,pelvis@unit(np.array([1.,0.,-sg*.11]))))
        pole=a-(a*full).sum(1)[:,None]*full
        natural=unit(natural-(natural*full).sum(1)[:,None]*full)
        w=smooth(.01,.108,mag(pole))*smooth(-.23,.47,(unit(pole)*natural).sum(1))
        pole=unit(ease(approach(natural,unit(pole),w),.61))
        U,V=lengths(r,s)
        target=a+b
        if hero:
            # Move the rotation centre out of the heel to the malleoli
            # without translating the sole away from an existing contact.
            desired=m.P[foot]+m.Q[foot]@(r.P[foot]-o.P[foot])
            root=hip+Q['pelvis']@r.delta[th]
            local=unit(a)*U+unit(b)*V
            target=approach(local,desired-root,.78*smooth(.32,.062,m.P[foot][:,1]))
        reach=np.sqrt(U*U+V*V+2*U*V*np.cos(np.deg2rad(146.)))
        target=unit(target)*np.maximum(reach,mag(target))[:,None]
        leg(r,Q,s,target,pole,.0009)
        # Preserve heel-to-toe roll. Long local twist can point the toe
        # backward, especially during a one-legged kick.
        unroll=inv(m.Q[calf])@m.Q[foot]
        follow=Q[calf]@lim_q(unroll,1.07)
        old=m.Q[foot]
        footq=Q[calf]@lim_q(inv(Q[calf])@old,1.295)
        Q[foot]=footq
        Q[toe]=Q[foot]@lim_q(inv(old)@m.Q[toe],.71)
def place(r,Q,hip,clip,time):
    return Note(n=len(time),Q=Q,P=r.fk(Q,hip),time=time,t=float(time[-1]),clip=clip)
def wave(r,Q,s,time,aim,old):
    sg=SIGN[s]
    a=mag(r.delta['lowerarm_'+s]);b=mag(r.delta['hand_'+s])
    u=time/time[-1]
    w=smooth(.022,.25,u)*smooth(.97,.74,u)
    # Upper arm lifts clear of the head. The forearm pivots above the
    # elbow, and the hand follows with smaller, delayed wrist movement.
    reach=unit(np.c_[sg*(.64+u*0),-.38+u*0,.664+u*0])
    sway=np.sin((u-.261)*5.*np.pi)
    arm=unit(np.c_[sg*(.017+.369*sway),1.+u*0,.219+.056*sway])
    up=unit(approach([sg*.153,-1.,-.066],reach,w))
    normal=unit(approach(np.broadcast_to(-X,up.shape),unit(np.cross(reach,arm)),w))
    elbow_dir=unit(np.cross(normal,up))
    a=np.arccos(np.clip((arm*reach).sum(1),-1.,1.))
    amount=lerp(.301,a,w)[:,None]
    forward=up*np.cos(amount)+elbow_dir*np.sin(amount)
    flex_arm(r,Q,s,mul(Q['spine_03'],up),mul(Q['spine_03'],forward),-.135+.73*w,.061+.113*sway*w,-.04+.223*w)
def arm_action(r,o,m,Q,hip,s,hero):
    sg=SIGN[s]
    u='upperarm_'+s;f='lowerarm_'+s;h='hand_'+s
    source=m.P[h]-m.P[u]
    span=lambda k:mag(k.delta[f])+mag(k.delta[h])
    old=m.P[f]-m.P[u]
    wrist_ray=source*(span(r)/span(o))
    hands=m.clip in ('Release','Pass','Gather','Taste','Kneel','Roller','Lift','DrawCord','Seat','Lower','Offer','Reverence')
    if hero and hands:
        new=r.fk(Q,hip)[u]
        aim=m.P[h]-new
        # Longer arms can reach these grips at the original times. Keep
        # a neutral hang when this is the resting arm.
        isFree=smooth(.136,.036,source[:,2])*smooth(-.16,-.33,source[:,1])
        wrist_ray=approach(aim,wrist_ray,isFree*.91)
    if m.clip=='Wave' and s=='r':
        return wave(r,Q,s,m.time,wrist_ray,old)
    if m.clip=='Rest' or (m.clip in ('Nod','Wave') and s==('r' if m.clip=='Nod' else 'l')):
        torso=Q['spine_03']
        drift=np.sin(m.time*2*np.pi/m.t)*sg
        upward=np.c_[sg*(.145+drift*.014),-1.+drift*.0,-.088+.045*drift]
        lower=np.c_[sg*(.058+.018*drift),-1.+drift*.0,.205+.057*drift]
        flex_arm(r,Q,s,mul(torso,upward),mul(torso,lower),-.122,.044,-.056)
        return
    if m.clip=='Nod' and s=='l':
        u0=m.time/m.t
        w=smooth(0.,.287,u0)*smooth(1.,.693,u0)
        wrist_ray=approach(unit(np.array([.129,-1.,.106]))*span(r)*.97,unit(np.array([-.37,-.43,1.]))*span(r)*.81,w)
        elbow(r,Q,s,wrist_ray,None,None,roll=-.61)
        return
    lock=hands or m.clip in ('Scull','Windlass','Brew','Measure','BeatDye','Reverse','ShoreUp','TrimWick','Receive','BringOil','WindSilk','Barrel','Rinse','Clap','Reckon','Offload','Inspect','RiverPipe')
    nohold=m.clip in ('Gaze','Sail','Dive','Float','Land','Climb','Tuck','Streamers','Lift','Drive','Guard','Pause','Somersault')
    elbow(r,Q,s,wrist_ray,old,None if nohold else m.Q[h],1.22 if lock else .85,lock)
def standing(r,m,Q,hip,hero):
    # The old rest clip is a wide fighting guard. Drop the raised
    # shoulders, release the forward hunch and keep a staggered foothold.
    passive=m.clip=='Rest'
    for key,amount in [('pelvis',.52),('spine_01',.61),('spine_02',.64),('spine_03',.755),('neck_01',.66),('Head',.57)]:
        if not passive and key!='pelvis':continue
        a=rv(Q[key])
        mean=a.mean(0)
        weight=amount if passive else .57
        base=np.array([.084 if r.name in ('Matron','RiverElder') else .016,-.053,.0])
        a+=(base-mean)*weight
        Q[key]=rot(a)
    n=m.n
    idx=sum(map(ord,r.name))
    beat=np.arange(n)/(n-1)*2*np.pi
    stagger=1 if idx%2 else -1
    spread=np.clip(.075*r.h,.108,.144)
    hip[:,0]=hip[:,0]*.29+stagger*(.016+.005*np.sin(beat))
    hip[:,2]=hip[:,2]*.26
    feet={}
    limits=np.full(n,10.)
    for s,d in SIGN.items():
        step=.078*stagger*d
        a=yaw(.184*d-skews(r,s))
        q=np.tile(a,(n,1,1))
        Q['foot_'+s]=q
        Q['ball_'+s]=q
        dh=(r.v[r.sock[s]]-r.P['foot_'+s])@a.T
        feet[s]=np.tile(np.array([d*spread,-dh[:,1].min()+.002,step-.035]),(n,1))
        v=feet[s]-(hip+Q['pelvis']@r.delta['thigh_'+s])
        limits=np.minimum(limits,hip[:,1]+v[:,1]+np.sqrt(np.maximum(.105,(sum(lengths(r,s))-.004)**2-v[:,0]**2-v[:,2]**2)))
    hip[:,1]=np.minimum(limits-.001,ease(limits,2.32)-.005+.002*np.cos(beat))
    for s,d in SIGN.items():
        v=feet[s]-(hip+Q['pelvis']@r.delta['thigh_'+s])
        leg(r,Q,s,v,np.array([d*.158,.0,1.]),.002)
def quarter_turn(r,m,out):
    # Re-solve the grip, not the wrist origin. Pronation changes the palm's
    # offset even if the pivot is exactly on its old path.
    Q=out.Q
    for s,d in SIGN.items():
        u,f,h=(k+'_'+s for k in ('upperarm','lowerarm','hand'))
        pad=np.array([d*.098,.005 if s=='l' else .009,-.012])
        tip=m.P[h]+m.Q[h]@pad
        # While changing pegs the elbow can close past 145 degrees.
        # Arc the wrist instead, keeping the outer palm on its guide.
        U=mag(r.delta[f]);V=mag(r.delta[h]);L=mag(pad)
        radius=np.sqrt(U*U+V*V+2*U*V*np.cos(np.deg2rad(143.)))
        line=tip-out.P[u]
        C=mag(line)
        axis=unit(line);lead=m.Q[h]@pad
        cutoff=np.arccos(np.clip((C*C+L*L-radius*radius)/(2*C*L),-1.,1.))
        aim0=np.arccos(np.clip((unit(lead)*axis).sum(1),-1.,1.))
        weight=ease(np.maximum(cutoff-aim0,0.),.74)
        normal=unit(np.cross(axis,lead))
        hold=rot(weight[:,None]*normal)@m.Q[h]
        delta=out.P[h]-out.P[u]
        for k in range(8):
            aim=tip-out.P[u]-Q[h]@pad
            delta=lerp(delta,aim,.744)
            elbow(r,Q,s,delta,m.P[f]-m.P[u],hold,1.22,True)
    return place(r,Q,out.P['pelvis'],out.clip,out.time)

def freefall(r,m,out):
    # One continuous authored path spans a bar, a dive, a swim, the
    # ladder and a run back along the deck. Never ground a hanging body.
    t=m.time-(14.85 if r.name=='Runner' else 21.4)
    contact=(1.-smooth(-.016,.253,t)+smooth(12.98,13.427,t)
             +smooth(6.305,6.92,t)*smooth(10.117,9.492,t))
    free={k:q.copy() for k,q in out.Q.items()}
    caught=quarter_turn(r,m,out).Q
    Q=out.Q
    for s in SIDES:
        u,f,h=[k+'_'+s for k in ('upperarm','lowerarm','hand')]
        # Interpolate signed flexion and pronation around their own axes.
        # A linear blend of wrist and elbow positions can switch branches.
        n=unit(np.cross(r.delta[f],Z))
        axis=unit(r.delta[h])
        def angles(q):
            U=q[u]
            V=q[f]
            fore=V@axis
            upper=U@unit(r.delta[f])
            hinge=U@n
            bend=np.arctan2((fore*np.cross(hinge,upper)).sum(1),(fore*upper).sum(1))
            flat=rotation(r.delta[h],Z,fore,np.cross(hinge,fore))
            twist=(rv(V@inv(flat))*fore).sum(1)
            return bend,twist,inv(V)@q[h]
        b0,t0,p0=angles(free)
        b1,t1,p1=angles(caught)
        U=mix(free[u],caught[u],contact)
        fore=mul(rot((U@n)*lerp(b0,b1,contact)[:,None]),U@unit(r.delta[f]))
        flat=rotation(r.delta[h],Z,fore,np.cross(U@n,fore))
        V=rot(fore*lerp(t0,t1,contact)[:,None])@flat
        Q[u],Q[f],Q[h]=U,V,V@mix(p0,p1,contact)
    return place(r,Q,out.P['pelvis'],m.clip,m.time)

def correct(r,o,m,hero):
    Q={k:q.copy() for k,q in m.Q.items()}
    hip=m.P['pelvis'].copy()
    if hero:
        hip[:,1]+=np.clip(hip[:,1]/o.P['pelvis'][1],0.,1.)*(r.P['pelvis'][1]-o.P['pelvis'][1])
    if m.clip in ('Rest','Nod','Wave','Talk','Call','Point','Pause','Sip'):
        for s in SIDES:Q['clavicle_'+s]=mix(Q['spine_03']@turn(2,-SIGN[s]*.091),Q['clavicle_'+s],.26 if m.clip=='Rest' else .71)
    if m.clip in ('Rest','Nod','Wave','Talk','Call','Point','Pause','Sip','Pick','Gaze','Reverence','Offer'):
        standing(r,m,Q,hip,hero)
    else:map_legs(r,o,m,Q,hip,hero)
    for s in SIDES:arm_action(r,o,m,Q,hip,s,hero)
    out=place(r,Q,hip,m.clip,m.time)
    if m.clip not in ('Dive','Float','Sail','Climb','Somersault'):
        low=lambda j,m:np.minimum(*[j.skin(m,j.sock[s])[:,:,1].min(1) for s in SIDES])
        floor=low(r,out)
        base=low(o,m) if hero or m.clip in ('Stalls','Clap','Drive','Balance','Lift','Windlass','Scull') else np.zeros_like(floor)
        shift=ease(np.clip(np.maximum(.0018,base)-floor,-.14,.154),.64)
        hip[:,1]+=shift
        out=place(r,Q,hip,m.clip,m.time)
    if m.clip=='Windlass':out=quarter_turn(r,m,out)
    if m.clip=='Somersault':out=freefall(r,m,out)
    if m.clip in ('Rebound','RiverPipe'):
        from stride_riverband import band
        out=band(r,m,out)
    return out
