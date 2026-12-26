"""Motion adaptation to the river cast.
Use the captured pose for timing and body dynamics, match stride distance
to movement, constrain limb planes and lock each shoe on the moving floor.
"""
from stride_take import *
from stride_measure import metrics,line
from scipy.interpolate import CubicSpline
from scipy.optimize import minimize
Z=np.array([0.,0.,1.])
Y=np.array([0.,1.,0.])
X=np.array([1.,0.,0.])
E=np.eye(3)
# Speed in m/s, frame count at 60 Hz. Phase zero is left midstance.
CUTS={'Stride':('35_01',1.53,62,0),'Canter':('35_18',3.27,44,1),'Flight':('127_08',6.26,34,2)}
def lengths(r,s):
    return mag(r.delta['calf_'+s]),mag(r.delta['foot_'+s])
def rotation(a,b,c,e):
    return axes(c,e)@inv(axes(a,b))
def solve(u,v,target,pole,extra=.0034):
    # Two positive segments, never select the reverse-bending branch.
    d=unit(target)
    normal=unit(np.cross(d,pole))
    towards=np.cross(normal,d)
    l=np.clip(mag(target),abs(u-v)+.002,u+v-extra)
    along=(u*u-v*v+l*l)/(2.*l)
    first=d*along[:,None]+towards*np.sqrt(np.maximum(0.,u*u-along*along))[:,None]
    second=d*l[:,None]-first
    return first,second,normal
def leg(r,Q,s,target,pole,extra=.0034):
    a= r.delta['calf_'+s];b=r.delta['foot_'+s]
    up,down,normal=solve(mag(a),mag(b),target,pole,extra)
    Q['thigh_'+s]=rotation(a,Z,up,np.cross(normal,up))
    Q['calf_'+s]=rotation(b,Z,down,np.cross(normal,down))
def flex_arm(r,Q,s,upper,fore,roll=.0,wrist=.0,pitch=.0,normal=None):
    # Thumb leads, knuckles face out. Keep the arm hinge in the elbow
    # plane and put pronation in the forearm. Positive bend only.
    sg=SIGN[s];u=unit(upper);v=unit(fore)
    a=r.delta['lowerarm_'+s];b=r.delta['hand_'+s]
    if normal is None:normal=unit(np.cross(u,v))
    U=rotation(a,Z,u,np.cross(normal,u))
    V=rotation(b,Z,v,np.cross(normal,v))
    Q['upperarm_'+s]=U
    Q['lowerarm_'+s]=rot(v*(sg*np.asarray(roll)[...,None]))@V
    Q['hand_'+s]=Q['lowerarm_'+s]@turn(1,-sg*np.asarray(pitch))@turn(2,-sg*np.asarray(wrist))
def upper_body(r,t,style,arm=True):
    p=t.P;R0=t.Q
    Q={k:np.broadcast_to(E,(t.n,3,3)).copy() for k in r.names}
    # Spine swings counter to the pelvis. Keep the head independent.
    for k,j,f in [('pelvis','Hips',1.),('spine_01','Spine',.95),('spine_02','Spine1',.97),
                  ('spine_03','Spine2',1.),('neck_01','Neck',.83),('Head','Head',.82)]:
        q=rv(R0[j])
        q-=q.mean(0)*[.10,.74,.77]
        if t.key.startswith('K_'):
            # SOMA takes have no text guidance and often look towards the
            # constraint line. Preserve the movement of the chain while
            # setting the gaze to street height and balancing the trunk.
            from kimodo_stride import carriage
            q=carriage(q,k,t)
        if style==2:q[:,0]*=.83
        if k=='Head':q[:,0]=q[:,0]-q[:,0].mean()*.74+.022
        Q[k]=rot(q*f)
    for s,side in zip(SIDES,('Left','Right')):
        sg=SIGN[s]
        chest=Q['spine_03']
        q=p[side+'Arm']-p[side+'Shoulder']
        # Retain chest rotation and shrug without carrying the source
        # performer's resting clavicle angle.
        base=unit(mul(inv(chest),q))
        shrug=between(base.mean(0),base)
        Q['clavicle_'+s]=chest@mix(E,shrug,.806)@turn(2,-sg*(.12 if style==0 else .072))
        if not arm:continue
        u=unit(p[side+'ForeArm']-p[side+'Arm'])
        v=unit(p[side+'Hand']-p[side+'ForeArm'])
        flex=np.arccos(np.clip((u*v).sum(1),-1.,1.))
        normal=unit(np.cross(u,v))
        # Reconstruct the hinge normal even for straight-arm style takes.
        w=smooth(.074,.39,flex)
        normal=unit(lerp(-X,normal,w[:,None]*.90))
        normal=unit(normal-X*np.maximum(0.,.53+normal[:,0:1]))
        span=np.array([r.P['upperarm_l'][0],-r.P['upperarm_r'][0]]).mean()
        open_extra=.065+(.181-span)*.84
        u[:,0]=sg*np.clip(sg*u[:,0]+open_extra,.087 if style==0 else .025,.41)
        if style==0:u[:,2]-=.057
        if style==0 or r.name=='FerryRunner':
            # The quiet walk takes were recorded with a short arm arc.
            # Ease the forward counter-swing into the rig's longer sleeves.
            beat=np.sin(t.x*2*np.pi-.043)*sg
            boost=1.
            if t.key.startswith('K_'):
                boost=.27
                if t.key.startswith('K_loose'):
                    u[:,0]+=sg*.13
                    u[:,1]+=sg*.084
                if t.key.startswith('K_lithe'):boost=.038
            u=mul(turn(0,-beat*boost*[.112 if r.name!='FerryRunner' else .161,.147,.164][style]-[0.,.055,.114][style]),u)
        u=unit(u)
        bent=unit(np.cross(normal,u))
        if style==0: flex=flex*.893
        elif style==1: flex=flex*.973
        else:flex=flex*.989
        flex=np.clip(flex,.141,2.267)
        v=u*np.cos(flex[:,None])+bent*np.sin(flex[:,None])
        # Palm trails the wrist as the arm reverses.
        roll=[-.11,.133,.083][style]+.063*v[:,2]
        wrist=.052+.046*u[:,2]
        pitch=-.025+.05*np.sin(t.x*np.pi*2)*sg
        flex_arm(r,Q,s,u,v,roll,wrist,pitch)
    return Q
def skews(r,s):
    ix=r.sock[s];shoe=r.v[ix]
    floor=shoe[shoe[:,1]<np.percentile(shoe[:,1],31.)][:,[0,2]]
    if len(floor)<6:return 0.
    eig,A=np.linalg.eigh(np.cov(floor.T))
    d=A[:,1]*np.sign(A[1,1])
    return np.clip(np.arctan2(*d),-.74,.74)
def fix_track(points,centre,stride):
    # Integrate the negative displacement of the same contact point over
    # each frame, permitting heel-to-toe rollover with a changing pivot.
    n=len(points);k=np.arange(n)
    nxt=np.roll(points,-1,axis=0)
    ix=(points[:,:,1]+nxt[:,:,1]).argmin(1)
    d=points[k,ix]-nxt[k,ix]
    d[:,2]-=stride/n
    return integrate(d,centre)
def integrate(d,centre):
    n=len(d)
    ii=(centre-n//2+np.arange(n))%n
    acc=np.zeros_like(d);acc[ii[1:]]=np.cumsum(d[ii[:-1]],axis=0)
    return acc-acc[centre]
def phase(t,s):
    return (t.x+(.5 if s=='l' else 1.))%1.-.5
def approach(p,q,w):
    return lerp(p,q,np.asarray(w)[:,None])
def ease_arc(target,fixed,centres,sigma):
    # Minimize acceleration and jerk outside the support interval, with
    # equality constraints on the recorded heel / toe contact trajectory.
    n=len(target);D=np.roll(np.eye(n),1,axis=0)-np.eye(n)
    A=D@D;B=A@D
    H=np.eye(n)+sigma**4*(A.T@A)+.82*sigma**6*(B.T@B)
    rows=np.where(fixed)[0]
    H[rows]=np.eye(n)[rows]
    g=target.copy();g[rows]=centres[rows]
    return np.linalg.solve(H,g)

def sole_plan(r,Q,t,s,style,stride):
    # Shoe pitch and swing come from the capture. Estimate the standing
    # orientation independently, some actors point their feet outward.
    side='Left' if s=='l' else 'Right'
    sg=SIGN[s];ank=t.P[side+'Foot'];toe=t.P[side+'ToeBaseEnd']
    n=t.n;u=phase(t,s);centre=abs(u).argmin()
    U,V=lengths(r,s);scale=(U+V)/t.leg
    v=toe-ank
    a=np.unwrap(np.arctan2(-v[:,1],v[:,2]))
    a-=np.median(a[abs(u)<.066])
    a*=np.interp(style,[0,1,2],[.91,.978,.992])
    a=gf(a,n*.012,mode='wrap')
    # Floor attitude through flat support, then through toe-off.
    a*=smooth(.012,[.17,.105,.078][style],abs(u))
    a=np.clip(a,-.377,1.958)
    splay=[.095,.056,.048][style]*sg
    skew=skews(r,s)
    swing=smooth(.115,.33,abs(u))
    legvector=ank-t.P[side+'Leg']
    roll=np.clip((legvector[:,0]-legvector[:,0].mean())*1.4,-.127,.127)*swing
    q=yaw(splay)@turn(2,roll)@turn(0,a)@yaw(-skew)
    Q['foot_'+s]=q
    # If the marker pivot is near the ankle keep the sole stiff.
    joint=r.delta['ball_'+s];dist=mag(joint)
    flex=np.maximum(0.,a-.14)*smooth(.386,.29,u)*smooth(.0,.143,u)*.48*smooth(.046,.127,dist)
    Q['ball_'+s]=yaw(splay)@turn(2,roll)@turn(0,a-flex)@yaw(-skew)
    dx=r.v[r.sock[s]]-r.P['foot_'+s]
    toe_weight=r.weight(['ball_'+s])[r.sock[s]]
    rotated=dx@inv(q)
    rotated+=((dx-joint)@inv(Q['ball_'+s]-q))*toe_weight[None,:,None]
    zero=-rotated[:,:,1].min(1)
    span=fix_track(rotated,centre,stride)
    # Set down the heel ahead of the centre of gravity. In the follow-
    # through clear the toe by the amount actually seen in the capture.
    start,end=[(-.24,.269),(-.101,.139),(-.052,.103)][style]
    gap=np.maximum(start-u,u-end)
    width=[.091,.1,.099][style]
    lock=smooth(width,0.,gap)
    travel=ank.copy()
    travel[:,0]=sg*np.clip(.057+(.014 if not style else -.009)+.68*sg*(ank[:,0]-ank[:,0].mean()),.028,.184)
    travel[:,2]*=stride/(t.speed*t.duration)
    travel[:,2]=travel[:,2]*[.954,1.,1.015][style]-.023
    stance=span+np.array([sg*[.068,.045,.034][style],0.,[-.013,-.028,.012][style]])
    if t.key.startswith('K_'):
        width_change=.043 if t.key.startswith('K_loose') else -.022 if t.key.startswith('K_lithe') else .013 if t.key.startswith('K_soldier') else 0.
        travel[:,0]+=sg*width_change
        stance[:,0]+=sg*width_change
    goal=approach(travel,stance,lock)
    # Derive the clearance of the actual shoe, not the ankle. Weight
    # vertical swing by the original motion and ease through contact.
    ref=np.median(ank[abs(u)<.054,1])
    base=np.median(zero[abs(u)<.054])
    height=(ank[:,1]-ref)*scale-(zero-base)
    desired=[.062,.184,.278][style]
    height=gf(height,n*.029,mode='wrap')
    raw=np.maximum(height,0.)*(desired/max(.048,height.max()))
    lift=smooth(.0,[.058,.09,.1][style],gap)
    # Reserve minimum clearance at the passing position.
    clearance=lift*(np.maximum(raw,.024 if style==0 else .046))
    foot_down=clearance<.0152
    fixed=(foot_down|(np.roll(foot_down,-1)&(clearance<.018))|(np.roll(foot_down,1)&(clearance<.018)))
    goal=ease_arc(travel,fixed,stance,n*.037)
    lock=gf(fixed.astype(float),n*.023,mode='wrap')
    lock[fixed]=1.
    goal[:,1]=zero+.0016+clearance
    return Note(goal=goal,clearance=clearance,centre=centre,u=u,lock=lock,plane=span,skew=skew,
                ankle=ank,zero=zero,limit=U+V)

def soften_swing(r,Q,t,b,s,style):
    u,v=lengths(r,s)
    side='Left' if s=='l' else 'Right'
    src1=t.P[side+'Leg']-t.P[side+'UpLeg']
    src2=t.P[side+'Foot']-t.P[side+'Leg']
    flex=np.arccos(np.clip((unit(src1)*unit(src2)).sum(1),-1.,1.))
    # The knee cannot become a ruler at the back of the swing. Transfer
    # flex while the leg is free, leave the support targets invariant.
    root=b.hip+Q['pelvis']@r.delta['thigh_'+s]
    d=b.goal-root
    D=mag(d)
    q=np.arccos(np.clip((D*D-u*u-v*v)/(2.*u*v),-1.,1.))
    w=smooth(.015,.05,b.clearance)
    match=np.maximum(.19,flex-.108)
    f=q+(.61*(flex-q)+.32*np.maximum(match-q,0))*w
    f=gf(f,[1.36,1.03,.856][style],mode='wrap')
    length=np.sqrt(u*u+v*v+2.*u*v*np.cos(f))
    dw=(length-D)*smooth(.26,.93,w)
    b.goal+=unit(d)*dw[:,None]
    b.goal[:,1]=np.maximum(b.goal[:,1],b.zero+.0016+np.minimum(b.clearance,.023))
    b.clearance=b.goal[:,1]-b.zero-.0016

def hip_curve(r,Q,t,plans,style,free=False):
    L=np.mean([v.limit for v in plans.values()])
    p=t.P['Hips']
    hip=(p-p.mean(0))*(L/t.leg)*[.93,.984,.79]
    hip[:,1]+=L*[1.063,1.023,.969][style]
    hip[:,2]-=[.011,.001,.009][style]
    limits=np.full(len(p),100.)
    for s,b in plans.items():
        # Adapt to the different leg lengths, not a shared assumed height.
        reach=b.goal-(hip+Q['pelvis']@r.delta['thigh_'+s])
        depth=mag(reach[:,[0,2]])
        h=np.sqrt(np.maximum(.001,(b.limit-.0055)**2-depth*depth))
        limits=np.minimum(limits,hip[:,1]+h+reach[:,1]+(.35*smooth(.011,.046,b.clearance) if free else 0.))
    # Quadratic fit to the captured acceleration with a one-sided
    # extension constraint. Eliminate pops from lifting off either toe.
    x=hip[:,1]
    n=len(x)
    D=np.roll(np.eye(n),1,axis=0)-np.eye(n)
    A=D@D
    H=np.eye(n)+.95*(n*.048)**2*(D.T@D)+.42*(n*.048)**4*(A.T@A)
    bound=limits-x
    res=minimize(lambda d:(.5*d@H@d,H@d),np.minimum(bound,0.),bounds=list(zip(np.full(n,-1.),bound)),
                 method='L-BFGS-B',jac=True,options=dict(ftol=1.e-13,gtol=1.e-8,maxiter=350))
    hip[:,1]+=res.x
    return hip

def fit(r,key,speed,n,style=0,label='',finish=2,debug=False):
    assert n%2==0
    t=take(key,n)
    stride=speed*n/FPS
    Q=upper_body(r,t,style)
    plans={s:sole_plan(r,Q,t,s,style,stride) for s in SIDES}
    base=hip_curve(r,Q,t,plans,style,True)
    for s,b in plans.items():
        b.hip=base
        soften_swing(r,Q,t,b,s,style)
    for j in range(finish+1):
        hip=hip_curve(r,Q,t,plans,style)
        for s,b in plans.items():
            sg=SIGN[s]
            root=hip+Q['pelvis']@r.delta['thigh_'+s]
            aim=b.goal-root
            side='Left' if s=='l' else 'Right'
            knee=unit(t.P[side+'Leg']-t.P[side+'UpLeg'])
            lower=unit(t.P[side+'Foot']-t.P[side+'Leg'])
            norm=unit(np.cross(knee,lower))
            h=np.arccos(np.clip((knee*lower).sum(1),-1.,1.))
            # Stabilize the knee plane through extension. Forward bend is
            # the anatomical branch for a human leg, even in a sprint.
            w=.51*smooth(.21,.76,h)*smooth(-.32,.41,norm[:,0])
            src=unit(np.cross(aim,norm))
            pole=unit(approach(np.array([sg*.104,.0,1.]),src,w))
            leg(r,Q,s,aim,pole)
        P=r.fk(Q,hip)
        m=Note(n=n,P=P,Q=Q,time=t.x*n/FPS,t=n/FPS,clip=label or key,take=t,speed=speed)
        if j==finish:break
        for s,b in plans.items():
            pts=r.skin(m,r.sock[s])
            low=np.min(pts[:,:,1],axis=1)
            err=fix_track(pts,b.centre,stride)
            corr=err*b.lock[:,None]
            corr[:,1]=.0016+b.clearance-low
            b.goal+=np.clip(corr,-.026,.026)
    if debug:
        s='l'
        for k in ['pelvis','foot_l','calf_l','hand_l']:
            print(k,np.round(P[k][::max(1,n//12),1:].T*100).astype(int).tolist())
        print('pitch',np.round(np.rad2deg(rv(Q['foot_l'])[::max(1,n//12),0])).astype(int))
    for d in (P,Q):
        for k,v in d.items():
            assert len(v)==n and np.isfinite(v).all(),k
            d[k]=np.concatenate([v,v[:1]],axis=0)
    m.time=np.arange(n+1)/FPS
    m.n=n+1
    return m
def demo(tag='Pivot',angle=-70,joints=False,debug=False,version='Rover',name='FerryRunner',cuts=CUTS):
    from stride_studio import Studio,Image,ImageDraw,ImageFont
    W=220;H=317;num=7
    page=Image.new('RGB',((W+1)*num,(H+26)*len(cuts)),'#0e1416')
    font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',13)
    r=Rig(name,version)
    studio=Studio(r,W,H)
    draw=ImageDraw.Draw(page)
    results=[]
    for j,(k,args) in enumerate(cuts.items()):
        m=fit(r,*args,label=k,debug=debug)
        a=metrics(r,m,m.speed,m.speed);print(line(a));results.append(a)
        for ni in range(num):
            i=round((ni/num+.079)%1.*(m.n-1))
            b=studio.render(m,i,angle=angle,joints=joints)
            x=ni*(W+1);y=j*(H+26)
            page.paste(b,(x,y))
            draw.text((x+7,y+H+3),name+'  '+k+'  %02d'%i,font=font,fill='#dcc4a1')
    studio.close()
    page.save(CACHE/(tag+'.jpg'),quality=96,subsampling=0)
    (CACHE/(tag+'.json')).write_text(json.dumps(results,default=float,indent=2))
if __name__=='__main__':demo(debug=True)
