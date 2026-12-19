"""Two Kingfishers. Solve in unscaled skin coordinates; boat bar and fixed rungs
are shared constraints with the live game. +Y up, +Z forward, +X to the left.
No stretching. Record both raw contact residuals and the worst joint step.
"""
from halcyon import *
from tea_motion import Skin,X,Y,Z,lx,ly,lz,unit,orient,lerp,blend,swing,Rot,span
import sys
NAMES=('Runner','Traveller')
TAKE='Kingfisher01'
NICK='Somersault'
I=np.eye(3)
norm=np.linalg.norm

# Yaw positive turns forward toward +Y. Map the right side to -Y.
def body_frame(p,y):
    vecs=(np.array([sin(y),-cos(y),0.]),
          np.array([-sin(p)*cos(y),-sin(p)*sin(y),cos(p)]),
          np.array([cos(p)*cos(y),cos(p)*sin(y),sin(p)]))
    return np.array(vecs).T
def bind(o,at,lean=0,turn=0,roll=0,nod=0,gaze=0,shrug=0,twist=0,pitch=0):
    o.reset(.74)
    for k in o.L:o.L[k]=I
    o.local['pelvis']=at.copy()
    o.L['pelvis']=ly(twist)@lx(pitch)
    for side,s in zip('lr',(1,-1)):
        o.L['clavicle_'+side]=lz(s*shrug)
    o.body(lean=lean-pitch,turn=turn-twist,roll=roll,nod=nod,gaze=gaze)
def two(start,goal,plane,a,b):
    reach=norm(goal-start)
    d=(goal-start)/max(reach,1e-7)
    w=min(max(reach,abs(a-b)+.002),a+b-.0007)
    v=(a*a-b*b+w*w)/(2*w)
    c=unit(plane-d*np.dot(d,plane))
    joint=start+d*v+c*sqrt(max(0.,a*a-v*v))
    return joint,start+d*w
def joint(o,bone,child,v):
    o.W[bone]=v
    o.P[child]=o.P[bone]+v@o.local[child]
def bars(o,side):
    s=1 if side=='l' else -1
    return np.array([s*.098,.005 if s>0 else .009,-.012])
def hand_ik(o,side,goal,rot,pole):
    s=1 if side=='l' else -1
    a,b,c=[v+'_'+side for v in ('upperarm','lowerarm','hand')]
    start=o.P[a]
    wrist=goal-rot@bars(o,side)
    elbow,tip=two(start,wrist,pole,norm(o.local[b]),norm(o.local[c]))
    for q,n,u in [(a,b,elbow-start),(b,c,tip-elbow)]:
        joint(o,q,n,swing(o.local[n],u),)
    o.W[c]=rot
    return (o.P[c]+rot@bars(o,side))-goal

def leg_pose(o,side,raise_knee,curl,spread,toes,twist=0):
    s=1 if side=='l' else -1
    a,b,c,d=[n+'_'+side for n in ('thigh','calf','foot','ball')]
    r=ly(twist+s*spread*.42)@lz(s*spread)
    knee=r@lx(-raise_knee)
    shin=knee@lx(curl)
    for bone,child,rot in [(a,b,knee),(b,c,shin)]:
        joint(o,bone,child,rot@swing(o.local[child],-Y))
    joint(o,c,d,r@lx(toes))
    o.W[d]=o.W[c]
def plant(o,side,target,rot):
    # Anatomical hinge. Keep kneecaps facing the ladder on the way out.
    a,b,c,d=[n+'_'+side for n in ('thigh','calf','foot','ball')]
    start=o.P[a]
    direct=unit(target-start)
    pole=np.cross(direct,rot@X)
    knee,ankle=two(start,target,pole,norm(o.local[b]),norm(o.local[c]))
    for bone,child,axis in [(a,b,knee-start),(b,c,ankle-knee)]:
        joint(o,bone,child,orient(axis,rot@X)@orient(o.local[child],X).T)
    joint(o,c,d,rot)
    o.W[d]=rot
    return ankle-target
def keypath(t,steps):
    # Handoff one support at a time. Rungs must not move under planted feet.
    for j,(a,b,x,z) in enumerate(steps):
        if t<=b or j+1==len(steps):
            return np.array([x,z]),0.,j
        c,d,x2,z2=steps[j+1]
        if t<c:
            w=ramp(t,b,c);k=sin(pi*w)
            dx,dz=x2-x,z2-z
            return np.array([x+dx*w+(.033*k if dz>.11 else 0.),z+dz*w+k*(.025 if dz>.11 else .119)]),k,j+.5
def footstep(side,t):
    # Toe positions at rung or deck, measured in metres from water.
    l=[(7.53,7.931,LADDER,-.660),(8.184,8.526,LADDER,-.100),(8.801,9.184,LADDER,.460),
       (9.921,10.493,2.294,DECK),(10.897,11.305,1.608,DECK),(11.695,12.04,.738,DECK),
       (12.362,12.674,.319,DECK)]
    r=[(7.895,8.245,LADDER,-.380),(8.498,8.876,LADDER,.180),(9.147,9.957,LADDER,.740),
       (10.348,10.917,2.038,DECK),(11.319,11.721,1.133,DECK),(12.047,12.412,.466,DECK),
       (12.657,12.731,.203,DECK)]
    if side=="l" and 9.184<t<9.921:
        d=ramp(t,9.187,9.614);v=span(t,9.184,9.609,9.654,9.921)
        return (lerp(LADDER,2.294,ramp(t,9.475,9.921)),lerp(.46,DECK,d)+.09*v),.364*v,2.5
    if side=="r" and 9.957<t<10.348:
        w=ramp(t,9.961,10.321);u=sin(w*pi)
        return (lerp(LADDER,2.038,ramp(t,10.055,10.348)),lerp(.74,DECK,ramp(t,9.957,10.129))+.093*u),.443*u,2.5
    return keypath(t,l if side=='l' else r)
def handstep(side,t):
    # Hands come up level with the gunwale, push off and reach for the bar.
    l=[(6.927,7.68,LADDER,.180),(8.089,8.411,LADDER,.556),(8.761,9.783,LADDER,1.226)]
    r=[(7.088,8.003,LADDER,.24),(8.29,8.892,LADDER,.79),(9.213,9.786,LADDER,1.227)]
    return keypath(t,l if side=='l' else r)

def perform(o,i,t):
    clock=t+CAST[i]
    p,y=facing(i,t)
    b=body_frame(p,y)
    home=centre(i,t)
    target=lambda x,y,z:b.T@(np.array([x,y,z])-home)
    a=angle(i,t)
    e=entry(i)
    h=stay(a,GRIP)
    r=t-e
    hang=(1.-ramp(t,0.,.209))+ramp(t,12.949,13.425)
    swim=span(r,.42,1.016,4.437,5.283)
    dive=span(t,.003,.301,e-.512,e-.158)
    coast=span(t,.59,e-.13,e+.111,e+.866)
    cycle=2*pi*(r-.782)*1.037
    stroke=.5+.5*cos(cycle)
    wind=angle_track(i)(max(-12.5,min(0.,t)),1) if -12.5<t<=0 else 0.
    lift=span(t,-12.28,-3.88,-.324,.16)
    pump=lift*(.36+.33*cos(a*2.58)+.28*wind/v0(i))
    draw=lift*(.5+.5*sin(2.41*a-.85))
    walk=span(t,9.548,10.446,12.194,12.621)
    pull=span(t,6.923,7.217,9.552,10.218)
    w=sin((t-10.73)*pi/.417)
    raised=span(t,8.832,9.596,9.818,10.313)
    load=span(t,12.42,12.812,12.903,13.195)
    jaw=span(clock,(4.55,8.397)[i],(4.917,8.78)[i],(6.678,10.938)[i],(7.141,11.461)[i])
    pelvis=(.822,.909)[i]
    toe=(.067,.014)[i]-.010*ramp(t,9.177,9.719)
    ankle=(.122,.104)[i]
    climber=span(t,6.775,7.447,12.776,13.292)
    boot=pelvis-BALANCE-.043*walk-.017*pull-.043*raised-.03*load
    under=hang*((-.084,.082)[i]+.037*pump+.006*sin(clock*5.7)*lift)
    y0=under+(1-hang)*lerp((.004,.035)[i]-.026*dive,boot,climber)
    z0=-.142*dive+.016*pump-.055*load-.074*walk
    z0-=max(.13, LADDER+.565-home[0])*pull
    z0+=.047*hang+(1-hang)*.008*swim
    align=span(t,9.91,10.624,12.114,12.658)
    side=.027*w*align-.012*pull*sin(t*pi/.33)
    pivot=span(t,12.361,12.581,12.854,13.19)
    y0-=pivot*(home[2]-DECK-BALANCE+.067)
    at=np.array([side,y0-.023*w*w*align,z0])
    shrug=13.*hang+5.*dive+9.*swim+21.*i*coast
    lean=24.5*dive+pull*33.2+raised*10.3+walk*6.-swim*(12.+13.*stroke)+13.*load+lift*(5*pump-4.7*draw)
    gaze=lerp(-28.,26.,i)*jaw
    bind(o,at,lean,(-6.+i*12.)*jaw-4.1*w*walk,2.2*w*walk,15.*dive-9.*coast-swim*(19.+stroke*14.)-6.*pull-9.*raised-6.*load-7.*pump,gaze,shrug,4.1*w*walk,pitch=26.*pull)
    for side,s in zip('lr',(1,-1)):
        # Fold along the sagittal plane. Wet boots straighten before entry.
        scull=sin(cycle+1.15)
        kicks=sin(cycle+.768)
        bend=lift*(17.8*wind/v0(i)+37.2*draw)+dive*123.+swim*(15.+20.*scull)
        curl=5.8+lift*(12.+36.*draw)+dive*133.+swim*(27.+28.*kicks)
        widen=1.+2.41*hang+swim*(13.+12.*scull)+dive*5.
        leg_pose(o,side,bend+.5*s*lift,curl,widen,12.+23.*coast+swim*29.+16.*dive)
        support=span(t,7.033 if s>0 else 7.37,7.53 if s>0 else 7.895,12.884,13.04)
        if support>0:
            (x,z),off,gait=footstep(side,t)
            # A shallow plant allows the ball of the foot to find the rungs.
            knee=s*(.111+.018*pull)
            if s>0:z+=(.003 if i==0 else .008)*span(t,9.812,9.884,9.964,10.043)
            if s>0 and i==1:z+=.042*span(t,9.54,9.728,9.793,9.965)
            pos=target(x+ankle,knee,z+toe)
            # Three quarter turn over the front of the shoe. Rotate while
            # unloading one heel, leave the deck only after the knee opens.
            roll=ramp(t,12.345 if s>0 else 12.221,12.68 if s>0 else 12.49)
            pos=lerp(pos,np.array([.114*s,DECK+toe-home[2]+span(t,12.39,12.627,12.688,12.817)*(.051+.051*s),-.044]),roll)
            k='foot_'+side
            pos=lerp(o.P[k],pos,support)
            if t>12.38:
                pos[1]+=span(t,12.882,12.949,12.973,13.017)*(.022 if i==0 else .024)
            rot=blend(o.W[k],lx(11.6*off*(1.-roll)+pull*3.),support)
            err=plant(o,side,pos,rot)
            if off==0 and support==1. and (roll==0 or t>=12.819):o.feet.append((t,side,gait,norm(err)))
        # Extend on a continuous arc then gather the knees. Reach early for
        # the water on the west boat, enter feet first on the east.
        grip=np.array([s*PALM,GRIP-BALANCE,0.])
        palm=orient(np.array([.014*s,1.,.054])*s,-Z)
        # In the air the arms swing through a broad arc. Hands stay clear
        # of the released bar. Do not lerp straight through the shoulders.
        sweep=ramp(t,0.,.351)
        shoulder=o.P['upperarm_'+side]
        lr=.532 if i==0 else .472
        path=unit(np.array([s*(.113+sin(sweep*pi)*.46),cos(2.179*sweep),sin(2.179*sweep)*.986]))
        air=shoulder+path*lr
        if dive>0:
            knee=o.P['calf_'+side]+np.array([s*.049,-.062,.032])
            air=lerp(air,knee,span(t,.215,.393,e-.532,e-.216))
        go=unit(np.array([s*(.18+sin(coast*pi)*1.47),(-1 if i==0 else 1)+.31*(1.-coast),.03]))
        air=lerp(air,shoulder+go*lr,coast)
        pos=lerp(air,grip,hang)
        poin=orient(unit(air-shoulder)*s,np.array([s*.290,.15,-1.]))
        rot=blend(poin,palm,hang)
        pole=np.array([s*.538,-.27,-.984])
        if r>.113 and t<13.733:
            paddle=np.array([s*(.156+.87*(1.-abs(cos(cycle)))+.29*(1.-cos(cycle))),cos(cycle)-.212,.23+.486*sin(cycle)])
            paddle=lerp(paddle,np.array([s*.173,.902,.154]),ramp(t,5.803,6.161))
            crawl=shoulder+unit(paddle)*lr*.958
            wet=span(r,.113,.866,5.626,6.332)
            pos=lerp(pos,crawl,wet)
            rot=blend(rot,orient(unit(paddle)*s,np.array([1.*s,-.16,-1.])),wet)
            reach=span(t,6.001,6.954 if s>0 else 7.123,9.486 if s>0 else 9.468,10.542)
            if t>5.921:
                # Recover with both hands extended before the first catch. In the
                # transient turn use one wrist pole to avoid the arc discontinuity at pi.
                handoff=ramp(t,5.941,6.287)
                rot=blend(rot,orient(unit(paddle)*s,np.array([1.*s,-.16,-1.])),handoff)
                pos=lerp(pos,crawl,handoff)
            if reach>0:
                (x,z),off,step=handstep(side,t)
                goal=target(x+.126,s*.31,z)
                pos=lerp(pos,goal,reach)
                rot=blend(rot,orient(unit(np.array([.0,.41,1.]))*s,X*s),reach)
                pole=lerp(pole,np.array([s,-.6,-.39]),reach)
            strolling=span(t,9.718,10.536,12.713,13.438)
            if t>10.536:
                pos=grip;rot=palm
            if strolling>0:
                pointing=unit(np.array([s*.18,-1.,.3+.462*s*w]))
                prep=ramp(t,12.065,12.975)
                pointing=unit(lerp(pointing,np.array([s*.32,.746,.81]),prep))
                pos=lerp(pos,shoulder+lr*.925*pointing,strolling)
                rot=blend(rot,orient(pointing*s,X*s),strolling)
                pole=lerp(pole,np.array([s*.31,-.16,-1.]),strolling)
        err=hand_ik(o,side,pos,rot,pole)
        if (hang>=.99999 or (t>6.9 and t<=9.729 and reach>=.99999 and off==0)):
            if hang>=.99999:o.errors.append((clock,side,norm(err)*100.))
            else:o.ladder.append((t,side,step,norm(err)))
    return home,b

def acrobat(i,stride=1,save=False):
    name=NAMES[i]
    o=Skin(name,'r01','Rest',(0.,0.,0.),(1.,1.,1.),0)
    o.ladder=[];o.feet=[]
    for j in range(0,int(SPAN*30)+1,stride):
        clock=j/30.
        perform(o,i,clock-CAST[i])
        o.record(clock,np.zeros(3),I)
    print(name,'bar',max(o.errors,key=lambda e:e[-1]))
    for what in ['feet','ladder']:
        steps=getattr(o,what)
        print(what,[(s,j,round(float(100*r),2),round(t,2)) for t,s,j,r in
            [max([e for e in steps if e[1:3]==q],key=lambda e:e[-1])
             for q in sorted(set(e[1:3] for e in steps))]])
    roots=[]
    for (bone,key),uv in o.moves.items():
        if key!='rotation':continue
        R=Rot.from_quat(uv)
        step=np.rad2deg((R[1:]*R[:-1].inv()).magnitude())
        roots.append((round(float(step.max()),1),round(float((step.argmax()+1)*stride/30.-CAST[i]),3),bone))
    print('peak',sorted(roots,reverse=True)[:11])
    if save:
        assert max(x[-1] for x in o.errors)<.04
        assert max(x[-1] for x in o.ladder)<.002
        assert max(x[-1] for x in o.feet)<.002
        assert stride==1
        save_show(o,TAKE,NICK,'Bar, entry and ladder IK')
    return o
def save_show(o,rev,title,source):
    o.finish(rev,title)
    path=o.here/rev/'motion.json'
    rec=json.loads(path.read_text())
    rec['animations'][title]['source']=source+' by Tools/halcyon_motion.py, rest bones from the original Tripo skin'
    path.write_text(json.dumps(rec,indent=2))
if __name__=='__main__':
    for i in range(2):
        acrobat(i,4 if '--fast' in sys.argv else 1,'--write' in sys.argv)
