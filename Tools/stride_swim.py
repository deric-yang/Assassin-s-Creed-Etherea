"""Surface breast stroke. The dry-land capture supplies the catch,
recovery and whip kick. The waterline and buoyancy are retargeted here.
"""
from stride_jump import *
from stride_take import design
def cycle_fit(t,count,h=6):
    a=design(t,h)
    w=smooth(1.58,.5,np.abs(t-.5))**2
    b=a.T*w[None]
    return design(np.arange(count)/count,h)@np.linalg.solve(b@a+np.eye(1+2*h)*.003,b)
def stroke(count):
    key='125_04'
    # Hand spreads at a measured maximum. Recordings were made on land.
    peaks=np.array([2518,2720,2929,3120,3332])
    idx=np.arange(peaks[0],peaks[-2]+1)
    t=observed(key,idx,False,.047)
    w=cycle_fit(np.interp(idx,peaks,np.arange(len(peaks))-1.),count)
    P={k:w@v for k,v in t.P.items()}
    Q={k:rot(w@rv(v)) for k,v in t.Q.items()}
    return Note(n=count,P=P,Q=Q,x=np.arange(count)/count,meta=t.meta)
def join(r,Q,H,name,t):
    n=len(H)
    for k,x in Q.items():Q[k]=np.concatenate([x,x[:1]],axis=0)
    m=place(r,Q,np.vstack([H,H[0]]),name,np.arange(n+1)/FPS)
    m.metadata=dict(t.meta,adaptation='surface breaststroke' if name=='Swim' else 'stationary scull',period=n)
    return m
def stroke_body(r,t,still=False):
    Q={k:np.tile(E,(t.n,1,1)) for k in r.names}
    x=t.x*2*np.pi
    h=t.P['Head']
    breath=smooth(-.058,.31,h[:,1])
    if still:breath=.4+.3*np.sin(x+.42)
    w=.5+.5*np.sin(x-.197)
    bend=[.26,.24,.224,.211,.139,.119] if still else [1.327,1.266,1.199,1.135,.742,.486]
    tilt=[.069,.065,.061,.077,.055,.087] if still else [.195,.222,.262,.33,.393,.399]
    for k,a,b in zip(('pelvis','spine_01','spine_02','spine_03','neck_01','Head'),bend,tilt):
        q=turn(0,a-b*breath)
        twist=.064*np.sin(x+.672) if still else np.clip(rv(t.Q['Hips'])[:,1],-.24,.24)*.447
        Q[k]=yaw(twist)@q@turn(2,.032*(2.*w-1.))
    for s,d in SIGN.items():
        Q['clavicle_'+s]=Q['spine_03']@turn(2,-d*(.097+.035*breath))
    return Q,breath
def webbed(r,t,Q,still):
    for s,side in zip(SIDES,PREFIX):
        d=SIGN[s]
        src=t.P
        other='Right' if s=='l' else 'Left'
        def blend(k):
            return .57*src[side+k]+.43*src[other+k]*[-1.,1.,1.]
        wrist=blend('Hand')
        u=blend('ForeArm')-blend('Arm')
        low=blend('Hand')-blend('ForeArm')
        L,K=[mag(r.delta[k+'_'+s]) for k in ('lowerarm','hand')]
        palm='hand_'+s;arm='upperarm_'+s;fore='lowerarm_'+s
        # Draw the elbows around the rib cage, palms pressing through water.
        if still:
            ph=t.x*4.*np.pi+.34
            spread=np.cos(ph)
            goal=np.column_stack([d*(.187+.174*spread),-.137-.047*np.sin(ph),.308-.05*spread])
            hint=np.column_stack([np.full(t.n,d*.217),-.153+.036*np.sin(ph),.082+.042*spread])
        else:
            goal=L*unit(u)+K*unit(low)
            goal[:,0]=d*ease(np.clip(d*goal[:,0]+.022,-.135,.46),1.,True)
            goal[:,1]=np.clip(goal[:,1]*.68+.019,-.284,.074)
            goal[:,2]+=.069
            # Let the leading knuckles brush the surface during extension.
            # Keep the underwater catch low and drive the elbows out first.
            goal[:,1]+=.041+.048*smooth(.209,.451,goal[:,2])
            aim=unit(goal)
            goal=aim*np.minimum(L+K-.011,mag(goal))[:,None]
            hint=L*unit(u)
            hint[:,0]+=d*.072
            hint[:,1]+=.02
        elbow(r,Q,s,goal,hint,roll=0.)
        # Project the palm over the pull plane. Using a fixed world-up
        # target is singular when the forearm points straight down.
        q=Q[fore];n=q@Y;v=q@unit(r.delta[palm])
        aim=unit(np.stack([v[:,0]*.0,np.maximum(.08,v[:,2]),-v[:,1]],axis=1))
        angle=np.arctan2((np.cross(n,aim)*v).sum(1),(n*aim).sum(1))
        twist=ease(np.clip(angle,-1.35,1.35),1.76,True)
        Q[fore]=rot(v*twist[:,None])@q
        Q[palm]=Q[fore]@turn(2,-d*(.148+.081*np.sin(t.x*2*np.pi)))
def swim(r,still=False):
    n=138 if still else 94
    t=stroke(n)
    Q,breath=stroke_body(r,t,still)
    phi=t.x*2*np.pi
    webbed(r,t,Q,still)
    H=np.zeros((n,3))
    for s,side in zip(SIDES,PREFIX):
        d=SIGN[s]
        p=t.P
        L,V=lengths(r,s)
        if still:
            cycle=phi+(0 if d==1 else np.pi)
            goal=np.column_stack([d*(.132+.096*np.sin(cycle)), -.646+.119*np.sin(cycle+.19),-.092+.208*np.cos(cycle)])
            pivot=unit(np.column_stack([d*(.322+.082*np.sin(cycle)),np.full(n,.02),np.ones(n)]))
            point=.45+.133*np.sin(cycle)
        else:
            other='Right' if s=='l' else 'Left'
            def avg(key):return .57*p[side+key]+.43*p[other+key]*[-1.,1.,1.]
            a=avg('Leg')-avg('UpLeg')
            b=avg('Foot')-avg('Leg')
            u=unit(a);v=unit(b)
            # Re-centre the thighs beneath the surface. Keep the measured
            # timing of heel recovery and the extension after the catch.
            u[:,0]+=d*.065
            u[:,1]-=.163
            v[:,1]-=.101
            goal=L*unit(u)+V*unit(v)
            goal[:,1]=np.minimum(goal[:,1]-.059,-.052+.03*breath)
            goal[:,0]=d*np.maximum(.018,d*goal[:,0])
            pivot=unit(np.column_stack([d*(.441+.142*breath),-np.ones(n),np.zeros(n)]))
            point=.727-.441*breath
        leg(r,Q,s,goal,pivot,.0063)
        Q['foot_'+s]=Q['calf_'+s]@turn(0,point)@yaw(-skews(r,s)+d*.125)
        Q['ball_'+s]=Q['foot_'+s]@turn(0,-.09)
    H[:,2]=.015*np.sin(phi+.714) if still else -.074+.051*np.sin(phi-.77)
    H[:,0]=.021*np.cos(phi)
    Head=r.fk(Q,H)['Head']
    # In UE the capsule origin sits 2 cm below water. Keep the mouth
    # uncovered even between breaths and most of the kick submerged.
    H[:,1]=.942+(.035 if still else .018)+(.057 if still else .118)*breath-Head[:,1]
    return join(r,Q,H,'Tread' if still else 'Swim',t)
def review(tag='Current1',joints=False):
    from stride_studio import Studio,Image,ImageDraw
    w=292;h=192
    r=Rig('FerryRunner','Rover')
    studio=Studio(r,w,h)
    out=Image.new('RGB',((w+1)*5,(h+1)*4),'#101d21')
    for j,m in enumerate((swim(r),swim(r,True))):
        print(m.clip,[(q['side'],q['limb'],round(q['high']),round(q['low']),round(q['tip']),q['opposite']) for q in check(r,m)])
        print('joint z',[(b,*np.round((np.array([m.P[b][:,1].min(),m.P[b][:,1].max()])-.942)*100).astype(int).tolist()) for b in ('Head','spine_03','upperarm_l','hand_l','foot_l','pelvis')])
        for row in range(2):
            for col in range(5):
                i=round((m.n-1)*(col/5+.023))
                centre=np.array([0.,.942 if not j else .632,.0])
                scale=1.51 if not j else 1.74
                v=studio.render(m,i,angle=93. if row==0 else 71.,pitch=0 if row==0 else 66.,height=scale,centre=centre,joints=joints)
                if row==0:
                    d=ImageDraw.Draw(v,'RGBA')
                    y=round(h*(.5-(.942-centre[1])/scale))
                    d.rectangle((0,y,w,h),fill=(27,92,122,88))
                    d.line((0,y,w,y),fill=(148,218,217,196))
                out.paste(v,((w+1)*col,(2*j+row)*(h+1)))
    out.save(CACHE/(tag+'.jpg'),quality=96)
    studio.close()
if __name__=='__main__':review()
