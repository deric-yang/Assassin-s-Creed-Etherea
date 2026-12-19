"""Climb cycles built around the shoulder girdle and alternating leg lift
from CMU 14_34. Preserve the timing offset between palm and toe contacts.
All tracks face +Z. The body is 43 cm from the wall in UE.
"""
from stride_swim import *
def ladder(n=56):
    idx=np.arange(265,736)
    k='14_34'
    b=observed(k,idx,direction=-2.981)
    # Two consecutive right wrist lifts, separating two ladder rungs.
    tau=np.interp(idx,[247.,365.,483.,610.,733.],[-.50,.0,.5,1.,1.5])
    W=cycle_fit(tau,n,3)
    P={k:W@p for k,p in b.P.items()}
    Q={k:rot(W@rv(q)) for k,q in b.Q.items()}
    return Note(n=n,x=np.arange(n)/n,P=P,Q=Q,meta=b.meta)

def travel(x,move,dist):
    # Grip is fixed until it leaves the wall. Reaches are cubic with
    # zero world speed at both ends, including the loop seam.
    x=np.mod(x,1.)
    return (smooth(0.,move,x)-x-(1.-move)*.5)*dist,np.sin(np.pi*np.clip(x/move,0.,1.))**2

def bind_arm(r,Q,s,offset,bias):
    a,b=[mag(r.delta[k+'_'+s]) for k in ('lowerarm','hand')]
    u,v,plane=solve(a,b,offset,bias,.004)
    flex_arm(r,Q,s,u,v,0.,0.,0.,-plane)
def reach(r,Q,s,t,hip,side):
    sg=SIGN[s]
    o='Left' if sg==1 else 'Right'
    x=t.x-.5*(sg==1)
    arm,wave=travel(x,.286,.77)
    lift,swing=travel(x+.129,.392,.77)
    P=r.fk(Q,hip)
    wrist=t.P[o+'Hand']
    elbow=t.P[o+'ForeArm']-t.P[o+'Arm']
    w=unit(elbow)
    spread=.269*sg+w[:,0]*.071+wave*sg*.039
    if side:
        along,wave=travel(x,.411,.58)
        spread=sg*(.277+wave*.017)-along
        arm=.052*sg+.043*wave
    y=.922+.671+arm
    z=.366-.074*wave
    goal=np.column_stack([spread,y,z])
    u=np.column_stack([sg*(.162+.116*wave),-.204+.105*w[:,1],w[:,2]*.081-.137])
    # Ease the reach just before the extension limit to preserve the
    # elbow plane when the next rung is at the edge of the arm span.
    aim=goal-P['upperarm_'+s]
    ext=sum(mag(r.delta[k+'_'+s]) for k in ('lowerarm','hand'))-.004
    length=mag(aim)
    ext=ext-.018*np.logaddexp(0.,(ext-length)/.018)
    aim=unit(aim)*ext[:,None]
    bind_arm(r,Q,s,aim,u)
    # Fingers point up the stone with the hand pressing forward. Limit
    # twist and extension separately to avoid a rolling over the wrist.
    normal=np.tile(-Z,(t.n,1))
    north=unit(np.column_stack([sg*(.07+.236*wave),1.-.15*wave,.108*wave]))
    q=axes(north*sg,normal)
    palm=np.where(r.weight(['hand_'+s])>.56)[0]
    for i in range(4):
        bind_arm(r,Q,s,aim,u)
        anatomical_hand(r,Q,s,q,.95)
        if not i==3:
            sk=r.skin(Note(n=t.n,P=r.fk(Q,hip),Q=Q),palm)
            push=.429-.064*wave-sk[:,:,2].max(axis=1)
            aim[:,2]+=ease(np.clip(push,-.023,.029),.98,True)
            hard=sum(mag(r.delta[k+'_'+s]) for k in ('lowerarm','hand'))-.006
            length=mag(aim)
            aim=unit(aim)*(hard-.013*np.logaddexp(0.,(hard-length)/.013))[:,None]
    across=.192*sg+.052*sg*swing
    if side:
        slide,swing=travel(x+.684,.421,.58)
        across=.227*sg-slide
        lift=sg*.11+.054*swing
    # Knees must clear the stones too. Abduct when lifting the forward
    # leg instead of hyperflexing it against the wall.
    ankle=np.column_stack([across+0.*x,.922-.581+lift,.277-.104*swing])
    target=ankle-P['thigh_'+s]
    knee=unit(t.P[o+'Leg']-t.P[o+'UpLeg'])
    high=smooth(-.814,-.317,target[:,1])
    pole=np.column_stack([sg*(.513+.637*high)+.201*knee[:,0],high*.116,.858-.241*high])
    # Press with the front half of each boot. Stay within plantar range.
    q=yaw(sg*(.198+.189*high)-skews(r,s))@turn(0,.373+.497*high+.112*swing)
    f='foot_'+s
    # Solve against the deformed toe, not the ankle bone. Leave one
    # millimetre between the boot and wall while carrying body weight.
    for it in range(5):
        leg(r,Q,s,target,pole)
        Q[f]=Q['calf_'+s]@lim_q(inv(Q['calf_'+s])@q,.942)
        Q['ball_'+s]=Q[f]@turn(0,-.062-.162*high)
        if it<4:
            sk=r.skin(Note(n=t.n,P=r.fk(Q,hip),Q=Q),r.sock[s])
            adjust=.429-.115*swing-sk[:,:,2].max(axis=1)
            target[:,2]+=ease(np.clip(adjust,-.056,.056),.81,True)

def wall(r,side=False):
    t=ladder()
    Q=upper_body(r,t,0,arm=False)
    w=t.x*2*np.pi
    x=Q['pelvis']@X
    H=r.P['pelvis']+np.column_stack([-.038*np.sin(w-.69)-x[:,1]*.051,
                   -.054+.015*np.cos(2*w-.77),-.052-.024*np.sin(2*w+.21)])
    if side:H[:,0]*=.54
    for j,a in zip(('pelvis','spine_01','spine_02','spine_03','neck_01','Head'),(.194,.229,.276,.265,-.119,-.273)):
        v=rv(Q[j])
        v=(v-v.mean(0))*[.74,.84,.93]
        v[:,0]+=a
        if side and j in ('Head','neck_01'):v[:,1]-=.19
        Q[j]=rot(v)
    for s,sg in SIGN.items():
        q=Q['clavicle_'+s]; p=rv(q)
        p[:,0]-=p[:,0].mean()-.187
        p[:,1]-=p[:,1].mean()+sg*.319
        p[:,2]-=p[:,2].mean()-sg*(.047+.109*np.sin(w+.531))
        Q['clavicle_'+s]=rot(p)
    for s in SIDES:reach(r,Q,s,t,H,side)
    m=join(r,Q,H,'Traverse' if side else 'Ascend',t)
    m.metadata.update(adaptation='lateral wall contact' if side else 'climb with fixed step contacts',advance_cm=58 if side else 77)
    return m
def review(tag='Stone1',joints=False,high=True):
    from stride_studio import Studio,Image,ImageDraw
    w=246;h=326
    r=Rig('FerryRunner','Rover')
    studio=Studio(r,w,h)
    out=Image.new('RGB',((w+1)*6,(h+1)*3),'#101d21')
    a=wall(r);c=wall(r,True)
    for j,m in enumerate([a,a,c]):
        if j!=1:
            print(m.clip,[(q['side'],q['limb'],round(q['high']),round(q['low']),round(q['tip']),q['opposite']) for q in check(r,m)])
            sk=r.skin(m)
            d=sk[:,:,2].max(axis=1)
            print('reach',np.round(np.percentile(d,[0,50,95,100]),3),'turn',sorted([(int(np.rad2deg(mag(rv(inv(q[1:])@q[:-1]))).max()),k)for k,q in m.Q.items()],reverse=True)[:4])
        for col in range(6):
            i=round((m.n-1)*col/6)
            centre=np.array([0.,.946,.0])
            scale=2.1
            v=studio.render(m,i,angle=90. if j==0 else 156.,pitch=0 if j==0 else 12.,height=scale,centre=centre,joints=joints)
            if j==0:
                d=ImageDraw.Draw(v,'RGBA')
                x=round(w*.5-h*.43/scale)
                d.line((x,0,x,h),fill=(148,218,217,197))
            out.paste(v,((w+1)*col,j*(h+1)))
    out.save(CACHE/(tag+'.jpg'),quality=96)
    studio.close()
if __name__=='__main__':review()
