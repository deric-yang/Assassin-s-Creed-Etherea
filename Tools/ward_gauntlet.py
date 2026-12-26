"""Single-hand patrol, two-hand guard and arrest poses for the city watch.

Start in the same 23-bone reference pose as the four equipment variants.
Set the weight over the right leg first, allowing the left to come through.
The arms solve around the moving body. The long grip follows the shaft,
not the desired point, including the breathing portion of the clip.
"""
from ward_forms import *
from watch_posts import SHAPES
from thread_gait import KIN,show
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d
import sys

SET=42
HOLD=138
SPEAR=np.array([
    (-.295,1.092,.158,.046,.996,.08),
    (-.335,1.137,.184,.165,.97,.182),
    (-.358,1.156,.156,.441,.716,.538),
    (-.346,1.123,.103,.662,.346,.665),
    (-.304,1.088,.078,.731,.043,.674),
    (-.29,1.08,.095,.726,.083,.684)])
FRAMES=[0,8,16,25,34,SET]

def gait(r,skin,style):
    idle=r.read('Rest')
    _,key,speed,n,kind=KIN['Garrison']
    m=fit(skin,key,speed,n,kind,'Patrol',finish=3)
    spear=style=='Pike'
    if spear:idle.clip='Sentry'
    else:
        m.clip=style+'Watch'
        idle.clip=style+'Idle'
    for s in SIDES:
        if s=='l' and style!='Round':continue
        A=Arm(r,idle,s)
        ref=SPEAR[0] if spear else np.array(SHAPES[style][s][0])
        held=A.fk(A.fit(ref[:3],unit(ref[3:])))
        for a in (idle,m):
            walking=a is m
            wave=tau*a.time/a.t
            low=wave+(0 if s=='r' else np.pi)
            chest=a.Q['spine_03']
            lean=mix(E,chest@chest[0].T,.22 if walking else .37)
            # The spear resists wrist roll. The lantern follows the
            # crook and the hanging load swings independently in UE.
            throw={'Pike':.081,'Lamp':.073,'Round':.079,'Backsword':.041}[style] if walking else .009
            dip=throw*np.sin(low-.37)+throw*.228*np.sin(2.*low+.5)
            lag=.0112*np.sin(low*2.+.741) if walking else .004*np.sin(low-.44)
            motion=[lean@turn(0,dip)@turn(2,lag)@held[0],
                    lean@turn(0,dip*.47+lag)@turn(2,lag*.69)@held[1],
                    mix(E,lean,.54)@turn(0,.159*dip+lag*.83)@turn(2,lag*.397)@held[2]]
            put_arm(a,s,motion)
    for a in [idle,m]:a.P=r.fk(a.Q,a.P['pelvis'])
    return idle,m

def set_feet(r,rest,style):
    spear=style=='Pike'
    t=np.arange(SET+HOLD+1)
    u=t/SET
    n=len(t)
    q={k:np.repeat(v[:1],n,axis=0) for k,v in rest.Q.items()}
    clip=Note(n=n,t=(n-1)/60.,clip='Brace' if spear else style+'Halt',time=t/60.,Q=q)
    def curve(v):return PchipInterpolator(FRAMES,v)(np.minimum(t,SET))
    act=curve([0.,.092,.402,.783,1.054,1.])
    beat=tau*np.clip((t-SET)/HOLD,0.,1.)
    breath=1.-np.cos(beat)
    settle=np.sin(beat)*breath
    force={'Pike':1.,'Round':.94,'Backsword':.842,'Lamp':.537}[style]
    hip=np.repeat(rest.P['pelvis'][:1],n,axis=0)
    hip[:,0]+=curve([0.,-.027,-.033,.019,.054,.045])*force+.003*settle
    hip[:,1]-=curve([0.,.031,.018,.046,.069,.057])*force+.0042*breath
    hip[:,2]+=curve([0.,-.012,.025,.066,.108,.091])*force+.004*settle
    for bone,factor in [('pelvis',.55),('spine_01',.72),('spine_02',.91),('spine_03',1.),
                        ('clavicle_l',1.),('clavicle_r',1.),('neck_01',.56),('Head',.36)]:
        yaw=((.181 if spear else -.064)*act+.017*settle)*factor
        lean=(act*.092*force-.012*breath)*factor
        pivot=(curve([0.,.049,.022,-.012,-.023,-.012])*force+.0061*settle)*factor
        q[bone]=turn(1,yaw)@turn(0,lean)@turn(2,pivot)@q[bone]
    for side,sg in SIGN.items():
        foot='foot_'+side
        ankle=np.repeat(rest.P[foot][:1],n,axis=0)
        move=np.clip((t-6.)/22.,0.,1.)
        land=smooth(0.,1.,move)
        arc=16.*move**2*(1.-move)**2
        if side=='l':
            ankle+=np.c_[land*(.077 if spear else .044),arc*.074,land*(.334 if spear else .274)]*force
            # Heel first. End with a yaw change only, both soles flat.
            tilt=turn(1,(.246 if spear else .086)*land)@turn(0,.179*np.sin(move*tau)*arc)
            q[foot]=tilt@q[foot]
            q['ball_l']=tilt@q['ball_l']
        root=hip+q['pelvis']@r.delta['thigh_'+side]
        aim=ankle-root
        # Blend the knee plane from the actual sentry. Do not pull the
        # ankle below the boot even when the pelvis dips on recovery.
        original=rest.P['calf_'+side][0]-root[0]
        k=unit(np.cross(unit(np.cross(aim[0],original)),aim[0]))
        bias=unit(np.array([sg*.164+.088,0.,1.]))
        pole=unit(approach(np.broadcast_to(k,aim.shape),bias,smooth(0.,.65,u)))
        leg(r,q,side,aim,pole,extra=.0007)
    clip.P=r.fk(q,hip)
    clip.move=act
    clip.breath=breath
    clip.settle=settle
    return clip

def solve(r,rest,style,m):
    t=np.arange(m.n)
    at=np.minimum(SET,t)
    sample=np.unique(np.r_[t[:SET:2],np.arange(SET,SET+HOLD,6),t[-1]])
    spear=style=='Pike'
    def follow(side,goal,axis,grip=False):
        arm=Arm(r,rest,side)
        root=m.P['upperarm_'+side]
        knots=sample if not grip else sample[sample>=18][::-1]
        prev=None
        solved=[]
        for i in knots:
            arm.p=root[i]
            prev=arm.fit(goal[i],axis[i],prev)
            solved.append(prev)
        if grip:knots,solved=knots[::-1],solved[::-1]
        params=CubicSpline(knots,np.array(solved))(np.maximum(knots[0],t))
        if side=='r':
            # A fast wrist turn can flip an almost-straight upper arm
            # between two equally accurate IK minima. Ease the free hinge
            # coordinates, then recover the shaft line from this solution.
            free=gaussian_filter1d(params,2.36,axis=0,mode='nearest')
            free+=(params[0]-free[0])*(1.-smooth(0.,9.,t))[:,None]
            params=approach(params,free,1.-smooth(23.,32.,t))
            params=approach(np.repeat(params[:1],len(t),axis=0),params,smooth(0.,8.,t))
        arm.p=root
        u,v,w,e,g=arm.fk(params)
        if grip or (side=='l' and style!='Round'):
            # Interpolate in elbow-local coordinates to retain the hinge
            # branch when a wrist comes across the chest.
            a=b=parent=np.eye(3)
            blend=smooth(3.,29. if grip else 35.,t)
            for j,target in zip(['upperarm_l','lowerarm_l','hand_l'],(u,v,w)):
                old=m.Q[j][0]
                delta=mix(a.T@old,inv(b)@target,blend)
                m.Q[j]=parent@delta
                a,b,parent=old,target,m.Q[j]
        else:put_arm(m,side,[u,v,w])
        return g,w@Z
    for side in ('r','l'):
        if spear and side=='l':
            dest=point+direction*.386
            follow('l',dest,-direction,True)
            continue
        if spear:
            # Keep the lowered socket just above the hip as it drops.
            track=PchipInterpolator(FRAMES,SPEAR)(at)
        else:track=PchipInterpolator([0.,.321,.673,1.],np.array(SHAPES[style][side]))(at/SET)
        track[:,1]-=.041*m.move
        track[:,0]+=.022*m.move
        track[:,2]+=.054*m.move
        track[:,1]-=.0058*m.breath
        track[:,0]+=.004*m.settle
        track[:,2]+=.0057*m.breath
        track[:,4]-=.013*m.breath
        track[:,3]+=.0082*m.settle
        point,direction=follow(side,track[:,:3],unit(track[:,3:]))
    m.P=r.fk(m.Q,m.P['pelvis'])
    if not spear:return 0.
    left=m.P['hand_l']+m.Q['hand_l']@mallet('l')
    return float(np.max(mag(left[29:]-dest[29:]))*100.)

def bake(style,plates=False):
    r=Rig('GateClerk','Flow')
    alt=Rig('ShieldFoot','Stand')
    idle,m=gait(r,alt,style)
    b=set_feet(r,idle,style)
    gap=solve(r,idle,style,b)
    clips=[idle,m,b]
    if plates:
        show(style+'March',alt,alt,m)
        view=deepcopy(b)
        view.n=SET+7
        show(style+'Aims',alt,alt,view,angles=(24.,-67.),n=8)
    feet={}
    for garment in [alt,r]:
        ground={}
        for s in SIDES:
            boot=garment.skin(b,garment.sock[s])
            height=boot[:,:,1].min(axis=1)
            floor=height[28:] if s=='l' else height
            ground[s]=dict(penetration_mm=round(float(1000.*max(0.,-height.min())),4),
                           rest_height_mm=round(float(1000.*max(abs(floor))),4))
        feet[garment.name]=ground
    audit=[]
    for c in clips:audit.extend(check(r,c))
    peak={k:round(float(np.rad2deg(mag(rv(inv(v[1:])@v[:-1]))).max()),3) for k,v in b.Q.items()}
    top=max(peak,key=peak.get)
    bad=[a for a in audit if a['bad'] or a['skew']]
    print(style,'shaft',round(gap,4),'joint',top,peak[top],'bad',len(bad),'feet',feet,flush=True)
    if bad:print(bad[:2])
    score=metrics(alt,m,m.speed,m.speed)
    stats=dict(grip_cm=gap,samples=sum(x['n'] for x in audit),misaligned=len(bad),peak_deg=peak[top],sole=feet,
               planted_slip_cm=[float(z['slide_cm_per_step']) for z in score['sides']])
    return r,clips,stats

def main():
    what=sys.argv[1:] or ['Pike',*SHAPES]
    data={};guard=[]
    for style in what:
        r,c,data[style]=bake(style,True)
        if style=='Pike':spear=c
        else:guard.extend(c)
    if len(what)!=4:return
    for style,d in data.items():
        assert d['misaligned']==0 and d['grip_cm']<.44 and d['peak_deg']<12.,(style,d)
        assert all(v['penetration_mm']<1.5 and v['rest_height_mm']<5. for group in d['sole'].values() for v in group.values())
    for folder,clips in [('OnDuty',spear),('Posts',guard)]:
        peaks,_=pack(r,clips,folder)
        print(folder,'peak',max(peaks,key=lambda x:x['delta_deg']),flush=True)
    (ROOT/'Design/Gauntlet.json').write_bytes((json.dumps(data,indent=2,default=float)+'\n').encode())
if __name__=='__main__':main()
