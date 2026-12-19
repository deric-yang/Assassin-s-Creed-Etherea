"""Working crews on the open wharf. Positions and paths are in metres on the Bian.
+X is forward and +Y is the actor's right. The handle is local +X of each prop.
Skeletal samples, two palm contacts, load orientation and foot placement share a clock.
"""
import landing_plan as plan
from dyer_motion import Skin, handle, unit, lx, ly, lz, lerp, ease, span, swing, blend
import sys, json, math, numpy as np
from math import radians, sin, cos, atan2, degrees, pi
from town import ROOT
X,Y,Z=np.eye(3)
TAU=2*pi
SPOOL=np.array([.334,0.,1.031])
JOBS={
    193:('Hauler','Offload','BurlapSack',.201,0),
    194:('InkMaster','Reckon','CountingBoard',.169,211),
    195:('Embroiderer','WindSilk','SilkCrank',.152,157),
    196:('Fisher','ChooseSilk','CocoonCreel',.179,201),
    197:('Matron','TrimWick','OilCruet',.174,193),
    198:('Woodworker','BringOil','OilCreel',.19,0),
    199:('SilkDyer','Squeeze','WringingCloth',.171,143),
    200:('Runner','Inspect','DyedBolt',.207,229),
}
def work(i,t):
    a=TAU*t
    c,s=cos(a),sin(a)
    lift=(.5-.5*c)**1.6
    F=Y
    up=Z
    if i==194:
        # Bring a row of notched tallies up to the eye, then watch the barge.
        C=np.array([.328+.04*c,.038*s,1.094+.231*lift+.023*sin(4*a)])
        F=unit(Y+X*(.137*s)+Z*(.043*sin(4*a)))
        up=ly(-14+37*lift)@Z
        p=dict(lean=9.4+3.4*c,turn=6*s,roll=2.5*cos(2*a),nod=9+10*c+3*sin(4*a),gaze=13*s+5*cos(3*a))
    if i==195:
        # Double outer drum. Grip centres orbit a fixed journal, even at very low speed.
        f=3*a+.47*s+.161*sin(3*a)
        up=ly(degrees(f))@Z
        C=SPOOL+up*.077
        p=dict(lean=14+5.3*sin(f)-4.4*cos(f),turn=4.61*s,roll=1.59*sin(3*a),nod=8.7-7.3*cos(f),gaze=4*sin(2*a))
    if i==196:
        C=np.array([.332+.034*c,-.046*s,1.05+.189*lift+.02*sin(6*a)*lift])
        F=unit(Y+.136*s*X+Z*.097*sin(5*a)*lift)
        up=ly(5-12*lift)@Z
        p=dict(lean=12+7*c,turn=-8*s,roll=4*sin(2*a),nod=11.5+6.5*c,gaze=6*s)
    if i==197:
        pour=span(t,.074,.4,.633,.878)
        C=np.array([.298+.103*pour,.018*sin(2*a),1.081+.062*pour+.012*s])
        F=unit(Y+.062*s*X+Z*.026*c)
        up=ly(6.+49*pour+.85*sin(6*a))@Z
        p=dict(lean=8+11*pour,turn=2.67*s,roll=-3.8*pour,nod=5+13.4*pour,gaze=-6*s)
    if i==199:
        f=2*a+.155*sin(2*a)
        C=np.array([.387+.033*cos(f),.034*s,1.039+.081*sin(f)-.041*c])
        F=unit(Y+.14*sin(f)*Z+.066*s*X)
        up=ly(10*sin(f-.51)+3*sin(a))@Z
        p=dict(lean=18.5+7.7*cos(f)-3.6*sin(f),turn=5.7*s,roll=4*sin(f),nod=13-4.6*sin(f),gaze=4*cos(f))
    if i==200:
        C=np.array([.33+.052*c,.067*s,1.104+.148*lift+.014*sin(3*a)])
        F=unit(Y-.187*s*X+Z*(.124*s+.045*sin(5*a)))
        up=ly(20*c+12*s)@Z
        p=dict(lean=11+5.1*c,turn=8*s,roll=-3.3*s,nod=9+11*c,gaze=12.6*sin(3*a))
    return p,C,F,unit(up-F*(F@up))

def desk(i):
    name,pose,item,w,length=JOBS[i]
    actor=Skin(name,'r01','Rest',(0.,0.,0.),(1.,1.,1.),0.)
    rows=[]
    bends=[]
    for frame in range(length):
        t=frame/30.
        p,C,F,U=work(i,frame/(length-1))
        actor.reset(.74)
        actor.body(**p)
        bends.append([handle(actor,t,k,C+d*F*w,F,False) for k,d in [('l',-1),('r',1)]])
        actor.record(t,actor.axes.T@C,np.eye(3))
        rows.append([*(100*C),*F,*U])
    print(i,'max wrist angle',np.max(bends,axis=0).round(1),'worst contact',max(actor.errors,key=lambda e:e[-1]))
    if i==195:
        axis=np.array(rows)[:,:3]/100-.077*np.array(rows)[:,6:]
        assert np.max(np.abs(axis-SPOOL))<.00001
    return actor,rows,None

def ground(i,x):
    if i==198:return plan.DECK
    d=plan.HIGH-plan.LOW
    if x<plan.LOW:return plan.BOTTOM
    if x>plan.HIGH:return lerp(plan.TOP,plan.DECK,min(1.,(x-plan.HIGH)/.09))
    return lerp(plan.BOTTOM,plan.TOP,(x-plan.LOW)/d)

def turn(a):
    return np.array([cos(radians(a)),sin(radians(a)),0.])
def foot(i,point,angle,side):
    d=1. if side=='r' else -1.
    at=point+.125*d*turn(angle+90.)
    return np.array([*at[:2],angle+d*5.])
def route(i):
    # Each stride is a pair of alternating world-locked contacts.
    grain=i==193
    A=np.array([7.449,plan.PORTER,0.]) if grain else np.array([10.746,-35.145,0.])
    B=np.array([10.912,plan.PORTER,0.]) if grain else np.array([10.746,-32.704,0.])
    fwd=0. if grain else 90.
    start=fwd-180.
    steps={s:[] for s in 'lr'}
    bases={s:foot(i,A,start,s) for s in 'lr'}
    clock=46
    def walk(src,dst,yaw,degs,count,period):
        nonlocal clock
        for k in range(count+1):
            side='rl'[k%2]
            weight=min(1.,(k+1)/count)
            at=lerp(src,dst,weight)
            to=foot(i,at,yaw+degs*weight,side)
            began=bases[side]
            steps[side].append((clock,clock+period-1,began,to))
            bases[side]=to
            clock+=period
    walk(A,A,start,180.,5,10)
    walk(A,B,fwd,0.,10 if grain else 7,16 if grain else 14)
    arrive=clock
    clock+=57
    walk(B,B,fwd,180.,5,10)
    walk(B,A,fwd+180.,0.,10 if grain else 7,14 if grain else 12)
    clock+=23
    return steps,clock,arrive
def foot_at(i,events,frame):
    x=events[0][2]
    lift=0.
    blending=None
    for a,b,p,q in events:
        if a>frame:break
        x=q
        if frame<b:
            v=(frame-a)/(b-a)
            x=lerp(p,q,ease(v,0,1))
            lift=sin(v*pi)**1.73
            blending=(p,q,ease(v,0.,1.))
            break
    px,py,yaw=x
    ds=turn(yaw)[0]
    z=ground(i,px)
    pitch=degrees(atan2(ground(i,px+.154*ds)-ground(i,px-.055*ds),.209))
    z+=max(0.,ground(i,px+.134*ds)-z-.134*sin(radians(pitch)))
    if blending is not None:
        p,q,h=blending
        def footing(a):
            x,_,dir=a
            ds=turn(dir)[0]
            tip=ground(i,x+.153*ds)
            heel=ground(i,x-.057*ds)
            return np.array([max(ground(i,x),.272*tip+.728*heel),degrees(atan2(tip-heel,.21))])
        z,pitch=lerp(footing(p),footing(q),h)
    return np.array([px,py,z,yaw,lift,pitch])

def ankles(i,clips):
    steps,duration,arrival=clips
    raw=[]
    for j in range(duration+1):
        raw.append([foot_at(i,steps[s],j) for s in 'lr'])
    raw=np.array(raw)
    root=np.mean(raw,axis=1)[:,[0,1,3]]
    from scipy.ndimage import gaussian_filter1d
    root=gaussian_filter1d(root,4.6,axis=0,mode='nearest')
    return raw,root
def solve_leg(sk,sign,p,palm):
    # Closed chain fit, bend the knee forwards. Bone lengths are taken from each rig.
    upper,lower,foot=['%s_%s'%(k,sign) for k in ('thigh','calf','foot')]
    pivot=sk.P[upper]
    g=sk.inv@p
    n=np.linalg.norm
    a,b=sk.local[lower],sk.local[foot]
    u,v=n(a),n(b)
    r=n(g-pivot)
    d=unit(g-pivot)
    h=np.clip(r,abs(u-v)+.002,u+v-.0005)
    pole=np.array([.161 if sign=='l' else -.161,0.,1.])
    q=(u*u-v*v+h*h)/(h*2.)
    knee=pivot+q*d+unit(pole-d*np.dot(d,pole))*math.sqrt(max(0.,u*u-q*q))
    for bone,vec,wanted in [(upper,a,knee-pivot),(lower,b,pivot+h*d-knee)]:
        sk.W[bone]=swing(sk.W[bone]@vec,wanted)@sk.W[bone]
    sk.P[lower]=pivot+sk.W[upper]@a
    sk.P[foot]=sk.P[lower]+sk.W[lower]@b
    sk.W[foot]=sk.inv@palm@sk.axes
    ball='ball_'+sign
    sk.W[ball]=sk.W[foot]
    sk.P[ball]=sk.P[foot]+sk.W[foot]@sk.local[ball]
    return n(sk.P[foot]-g)
def carry(i,smoothing=None):
    name,pose,item,w,_=JOBS[i]
    sk=Skin(name,'r01','Rest',(0.,0.,0.),(1.,1.,1.),0.)
    clips=route(i)
    feet,base=ankles(i,clips)
    _,limit,arrival=clips
    grain=i==193
    rows=[]
    course=[]
    metric=[]
    bends=[]
    heights=[]
    for j,(footpair,(x,y,angle)) in enumerate(zip(feet,base)):
        t=j/30.
        z=ground(i,x)+.009
        here=np.array([x,y,z])
        d,e=footpair[:,4]
        weight=span(j,5,20,arrival+26,arrival+45) if grain else 1.
        bend=span(j,0,19,23,45)+span(j,arrival,arrival+20,arrival+31,arrival+52)
        if not grain:bend*=.46
        # The sack compresses against the receiving stack, away from the visible trip.
        load=span(j,0,7,arrival+43,arrival+49) if grain else 1.
        targets=[]
        for k,(px,py,pz,yaw,lift,pitch) in enumerate(footpair):
            zoff=.057 if grain else .048
            p=lz(-angle)@(np.array([px,py,pz+zoff+.113*lift])-here)
            R=lz(yaw-angle)@ly(-pitch-6.*lift)
            targets.append((p,R))
        # Lower the pelvis to stay within the reach of the trailing boot on the ramp.
        sk.reset(.74)
        top=.919 if grain else .916
        shift=(d-e)*.034
        for k,(p,Q) in enumerate(targets):
            lateral=(.122 if k else -.122)+shift
            span_leg=sum(np.linalg.norm(sk.local[b]) for b in ('calf_l','foot_l'))
            top=min(top,p[2]+math.sqrt(max(.01,(span_leg-.027)**2-(lateral-p[1])**2-(p[0]-.019)**2)))
        top=top+.012*(d+e)-.116*bend
        if smoothing is not None:top=smoothing[j]
        heights.append(top)
        if smoothing is None:continue
        sk.local['pelvis']=sk.axes.T@np.array([-.041*bend,shift,top])
        sk.body(lean=6.4+3.5*weight+17*bend+2.1*(d+e),turn=3.74*(d-e),roll=2.4*(e-d),
                nod=4.7+9.1*bend+3.57*sin(t*1.72)*sin(pi*j/limit),gaze=6.23*(e-d))
        metric.append([solve_leg(sk,s,*target) for s,target in zip('lr',targets)])
        F=unit(Y+.052*(e-d)*X+.043*(d-e)*Z)
        U=unit(Z-F[2]*F)
        C=np.array([.358+.083*bend,shift*.62,top+(.227 if grain else .202)-.13*bend+.011*(d+e)])
        row=[]
        for side,dir in [('l',-1),('r',1)]:
            before={bone:sk.W[bone].copy() for bone in ('upperarm_'+side,'lowerarm_'+side,'hand_'+side)}
            if weight>0.:
                row.append(handle(sk,t,side,C+F*w*dir,F,False))
            else:row.append(0.)
            if weight<1.:
                swing_arm=lx(dir*18.*(e-d))
                for bone,R in before.items():sk.W[bone]=blend(swing_arm@R,sk.W[bone],weight)
        bends.append(row)
        sk.record(t,sk.axes.T@C,np.eye(3))
        if grain and weight<1.:
            if j<20:
                # A sack comes up through the supply box, then rests on its lip.
                ht=.898-.64*(1.-ease(j,0,10))
            else:
                # Let go above the open hopper. Settle below the plank rim.
                ht=.898-min(.84,4.10*(max(0,j-arrival-31)/30.)**2)
            C=lerp(np.array([.441,0.,ht]),C,weight)
        rows.append([*(100*C),*F,*U])
        course.append([*list(100*here),angle,weight,load])
    if smoothing is None:
        from scipy.ndimage import gaussian_filter1d,minimum_filter1d
        y=np.array(heights[:-1])
        soft=gaussian_filter1d(y,2.95,mode='wrap')
        # Stay below the analytic limit on a locked planted boot.
        lower=minimum_filter1d(np.minimum(.0,y-soft),7,mode='wrap')
        h=soft+gaussian_filter1d(lower,2.2,mode='wrap')
        return carry(i,np.r_[h,h[0]])
    print(i,'wrist',np.max(bends,axis=0).round(1),'feet cm',np.max(metric,axis=0)*100,'worst hand',max(sk.errors,key=lambda e:e[-1]))
    assert np.max(metric)<.002, (i,np.max(metric))
    assert abs(np.linalg.norm(np.array(course[0][0:3])-np.array(course[-1][0:3])))<.001
    if grain:rows[-1]=rows[0].copy()
    assert np.max(np.abs(np.diff(heights)))<.055
    return sk,rows,course

def prepare(save):
    moves={}
    jobs={}
    data={}
    for i,(name,pose,item,w,length) in JOBS.items():
        sk,rows,steps=desk(i) if length else carry(i)
        assert np.max(np.abs(np.array(rows[0])-rows[-1]))<.0001
        assert max(e[-1] for e in sk.errors)<.14
        slip=max(np.max(np.abs(np.array(track[0])-np.array(track[-1]))) for track in sk.moves.values())
        worst={key[0]:2*degrees(math.acos(np.clip(abs((np.array(v[:-1])*np.array(v[1:])).sum(axis=1)).min(),0,1))) for key,v in sk.moves.items() if key[1]=='rotation'}
        bone=max(worst,key=worst.get)
        print('  seam',round(slip,5),'largest step',bone,round(worst[bone],2),'degrees')
        assert slip<.001
        data[name]=dict(serial=i,key=pose,prop=item,palm_cm=max(e[-1] for e in sk.errors),
                        reach_cm=100*w,frames=len(rows),seam=slip,peak_deg=worst[bone],joint=bone)
        if save:
            rev='Landing01'
            sk.finish(rev,pose)
            fname=sk.here/rev/'motion.json'
            report=json.loads(fname.read_text())
            report['animations'][pose]['source']='Rest with original stance and hand IK in Tools/landing_moves.py'
            report['measurement']=data[name]
            fname.write_text(json.dumps(report,indent=2))
            jobs['B'+str(i)]=d=dict(prop=item,clip=pose,reach=100*w,frames=np.round(rows,6).tolist())
            if steps is not None:d.update(steps=np.round(steps,6).tolist())
            moves[name]=rev
    if save:
        (ROOT/'Content/River/Data/Landings.json').write_text(json.dumps(jobs,separators=(',',':')))
        (ROOT/'Design/landing_moves.json').write_text(json.dumps(moves,indent=1))
        (ROOT/'QA/LandingMoves.json').write_text(json.dumps(data,indent=1))
if __name__=='__main__':
    prepare('--save' in sys.argv)
