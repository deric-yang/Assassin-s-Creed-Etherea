"""A rubbing by hand. Arm targets and the hinged sheet share this
60 Hz score. Coordinates in the runner's bind, +X left, +Y up, +Z into
the shop. World positions become (+Z,-X,+Y) relative to the stance.
"""
from kin_sow import Palm
from booth_motion import *
from press_grip import corner, hold, SOLE
from scipy.optimize import least_squares

CONTACTS=((98,148),(163,213),(228,278))
STOPS=(46,148,213)
SET=314
LIFT=361
SHOW=436
READ=481
END=555
PAPER=.9266
WIDTH=.384
DEPTH=.256
TABLE=.8861
HOME=(.295,.527)
SIDE=.181
EDGE=.013
CLOCK=np.arange(END+1)

def script():
    # Local horizontal offset, distance forward, height of the rubbing
    # surface above the leaf. The stroke rolls across the wrist in the
    # last few centimetres before reversing for the next course.
    keys=[(0,.255,.304,.181),(23,.289,.433,.143),(39,*HOME,.01),(STOPS[0],*HOME,TABLE-PAPER),
          (53,*HOME,TABLE-PAPER),(65,.226,.589,.065),(79,-.086,.652,.068),
          (90,-.173,.634,.041)]
    for i,(a,b) in enumerate(CONTACTS):
        s=-(-1.)**i
        z=.55+.082*(1-i)
        if i:keys.append((a-7,s*.17,z+.036,.013))
        keys.extend(((a,s*.17,z,0.),(a+7,s*.149,z+.0008,0.),(a+25,.0,z-.001,0.),
                     (b-8,-s*.146,z+.0005,0.),(b,-s*.17,z,0.)))
    keys.extend(((288,.209,.485,.048),(297,.286,.515,.036),(308,*HOME,-.017),
                 (SET,*HOME,TABLE-PAPER),(SET+8,*HOME,TABLE-PAPER)))
    table=track(CLOCK,*keys)
    table[:,2]+=PAPER
    table[322:]=table[SET]
    # Centre line of the sheet, just below the top edge. Contacts stay
    # independent of the stiffness and bend of the ungripped region.
    grip=track(CLOCK,
       (0,.55-DEPTH/2+EDGE,PAPER,.035),(324,.55-DEPTH/2+EDGE,PAPER,.035),
       (343,.436,.942,.203),(LIFT,.436,.967,.32),(365,.435,.969,.324),
       (378,.422,1.032,.366),(395,.409,1.18,.335),(410,.425,1.292,.31),
       (SHOW,.449,1.397,.573),(455,.454,1.401,.575),(READ,.451,1.383,.581),
       (492,.435,1.37,.557),(503,.409,1.337,.512),(515,.37,1.296,.292),
       (536,.306,1.147,.17),(551,.254,1.073,.142),(END,.251,1.068,.142))
    return table,grip

def posture(r,table):
    t=CLOCK
    m=gesture(r,'PullProof',END)
    side=table[:,0]
    reach=table[:,1]
    first=smooth(0,44,t)
    work=first*smooth(350,311,t)
    pull=smooth(304,346,t)*smooth(428,363,t)
    aim=gf(side,5.3,mode='nearest')
    body=.081+.007*np.sin(t*.084)+gf((.476-.068*side+.427*(reach-.504)
          +.031*smooth(.18,.274,side))*work+.414*pull,4.,mode='nearest')
    shift=-.22*aim*work
    bias=(-.733*aim+.106)*work
    depth=.027+.114*work+.098*pull
    hip=m.P['pelvis']+np.c_[shift,-depth,.019+.069*work+.043*pull]
    # Keep gaze near the plate until the sheet is almost vertical.
    head=.364+.548*smooth(0,53,t)*smooth(438,380,t)+.319*smooth(490.,535.,t)
    bend(r,m,hip,body,bias,-.039*aim*work,head=head)
    return m

def corners(s,grip):
    sg=SIGN[s]
    tx,ty,ang=grip.T
    pad=np.stack([sg*np.full_like(tx,SIDE),ty,tx],1)
    free=track(CLOCK,
        (0,sg*.265,1.061,.29),(43,sg*.29,1.019,.34),
        (278,sg*.281,1.015,.347),(312,sg*.3,1.051,.377),
        (333,sg*.259,1.086,.411),(347,sg*.209,.987,.427),
        (357,sg*.185,.970,.435),(LIFT,sg*SIDE,.967,.436))
    active=smooth(346,LIFT,CLOCK)
    where=lerp(free,pad,active[:,None])
    return where,ang

class Binder(Palm):
    def contact(self,pos,goal,normal,forward,rest,prior,tip=False,strength=1.,turner=1.):
        straight=Z if tip else -Y
        sg=self.sg
        rest=np.array(rest,float)
        last=rest if prior is None else prior
        def cost(x):
            a,b,c=self.solve(x)
            el=pos+a@self.u
            hand=el+b@self.v
            spot=hand+c@self.pad
            f=c@(sg*X)
            return np.r_[(spot-goal)*355.*strength,(c@straight-normal)*26.*turner,
                  (f-forward)*(.53 if tip else 1.49),
                  (x-rest)*[.427,.421,.431,.199,.113,.86,.85],
                  (x-last)*(1.51 if tip else .843),max(0.,np.hypot(x[5],x[6])-.523)*26.,
                  min(0.,sg*el[0]-(.249 if tip else .073))*(84. if tip else 6.),
                  max(0.,el[1]-pos[1]+.027)*5.,
                  min(0.,hand[2]-.149)*14.,
                  min(0.,sg*hand[0]-(.208 if tip else -.179))*28.,
                  min(0.,hand[1]-.943)*51.,
                  min(0.,el[1]-.94)*17.]
        lim=[1.917,1.694,1.93]
        return least_squares(cost,last,
             bounds=([-v for v in lim]+[.204,-1.671,-.578,-.578],lim+[2.431,1.671,.578,.578]),
             max_nfev=71,ftol=1.e-8).x

def fit(r,m,s,table,grip,stride=3):
    isleft=s=='l'
    _,edge,gap=corner(r,s)
    pinch=Binder(r,s,edge)
    rubber=Binder(r,s,SOLE)
    # Left hand braces on the table, then gathers up the corner.
    heel=Binder(r,s,np.array([.137,-.016,.0]))
    tuck,theta=corners(s,grip)
    seed=[-.05,.07,.0,1.29,.0,.086,.12]
    prior=None
    keys=[]
    schedule=set(range(0,END+1,stride))|set(STOPS)|{53,SET,SET+8,LIFT,SHOW,READ,END,324,349}
    for a,b in CONTACTS:schedule|={a,b}
    for j in sorted(schedule):
        pos=m.P[pinch.a][j]
        across=(j>312 if isleft else j>322)
        if across:
            # Keep both elbows on the corresponding side as the sheet rises.
            # Lift by the edges. Rolling both palms flat forces the forearms
            # through the upper body, even with perfect endpoint coordinates.
            roll=-SIGN[s]*(.986+.278*smooth(366.,430.,j))*smooth(314.,351.,j)
            ca=np.cos(roll)
            lift=np.array([np.sin(roll),np.cos(theta[j])*ca,np.sin(theta[j])*ca])
            x=pinch.contact(pos,tuck[j],lift,unit(Z-SIGN[s]*.347*X),
                            seed,prior,tip=True,strength=.32+.68*smooth(322,357,j),
                            turner=.13+.87*smooth(322,360,j))
        elif isleft:
            u=smooth(0.,56.,j)*smooth(313.,288.,j)
            rise=smooth(286.,318.,j)
            goal=np.array([.27+.027*u+.042*rise,1.04-.144*u,.37+.109*u+.074*rise])
            tilt=.278+.066*u
            forward=unit(np.array([.038,-tilt,1.]))
            x=heel.contact(pos,goal,unit(np.array([-.041,-1.,-tilt])),forward,
                           seed,prior,strength=.32+.68*u,turner=.31+.69*u)
        else:
            y,z,h=table[j]
            aim=np.array([.046,0.,1.])
            x=rubber.contact(pos,np.array([-y,h,z]),-Y,unit(aim),seed,prior,
                             strength=.285+.715*smooth(8,45,j),
                             turner=.148+.852*smooth(7,45,j))
        keys.append([j,*x])
        prior=x
    # Discard the position-only samples at the instant of tool release.
    # Roll over the forearm on a longer arc after the palm lets go.
    keys=[p for p in keys if not ((301<p[0]<325) if isleft else (318<p[0]<335))]
    a=track(CLOCK,*keys)
    # Move through a released neutral hand on the way from palm-down
    # pressure to thumb-and-forefinger opposition.
    for k in range(7):
        filt=gf(a[:,k],4.47,mode='nearest')
        w=smooth(285,305,CLOCK)*smooth(356,336,CLOCK) if isleft else smooth(315,323,CLOCK)*smooth(361,344,CLOCK)
        a[:,k]=lerp(a[:,k],filt,w)
    a[:8]=lerp(gf(a,3.6,axis=0,mode='nearest')[:8],a[:8],smooth(2.,8.,CLOCK[:8,None]))
    pinch.export(m,a)
    inward=(SIGN[s]*m.P[pinch.b][LIFT:,0]).min()
    print('minimum outboard elbow at peel, mm',s,round(inward*1000.,1))
    assert inward>.18
    return a

def record(r,m,table,grip):
    # Fit a damped wet edge to the two real grip points and keep the
    # plane perpendicular to the top of the wooden handle.
    t=CLOCK
    tr=m.P['hand_r']+m.Q['hand_r']@SOLE
    face=m.Q['hand_r']@(-X)
    fore=np.arctan2(face[:,0],face[:,2])
    use=smooth(37,46,t)*smooth(322,314,t)
    lift=table.copy()
    deviation=tr-table[:,[0,2,1]]*[-1.,1.,1.]
    active=(t>=46)&(t<=SET)
    print('rubber deviation mm',np.round(np.abs(deviation[active]).max(0)*1000.,2),int(np.argmax(mag(deviation)*active)))
    # Do not allow interpolated reach error to sink the bristles.
    lift[:,0]=lerp(np.full_like(use,HOME[0]),-tr[:,0],use)
    lift[:,1]=lerp(np.full_like(use,HOME[1]),tr[:,2],use)
    lift[:,2]=lerp(np.full_like(use,TABLE),lift[:,2],use)
    angle=lerp(np.full_like(fore,.5*(fore[46]+fore[SET])),fore,use)
    v0=(m.Q['hand_r']@Y)[active]
    print('rubber up',np.rad2deg(np.arccos(np.minimum(v0[:,1],1.))).max().round(2))
    print('tool angle',np.rad2deg(fore[[46,98,148,213,278,314]]).round(1))
    transfer=[]
    for stroke,(a,b) in enumerate(CONTACTS):
        # Swept volume of soft bristles on the absorbent stock. Limit
        # expansion to the region already traversed by this stroke.
        y,z,h=lift[a:b+1].T
        transfer.append([round(float(y[0]),5),round(float(y[-1]),5)])
    errors=[]
    for s in SIGN:
        _,cornerpad,width=corner(r,s)
        where=m.P['hand_'+s]+m.Q['hand_'+s]@cornerpad
        dist=mag(where-corners(s,grip)[0])
        err=dist[LIFT:].max()*1000
        u,d=where[LIFT],where[SHOW]
        print('pad',s,round(width,2),'mm','peak',round(err,2),'mm',u.round(4),d.round(4))
        errors.append(err)
    score=np.c_[lift[:,1]*100,lift[:,0]*100,lift[:,2]*100,-angle,grip[:,:2]*100,grip[:,2]]
    m.metadata=dict(reference="FerryRunner / Rest stance",last_frame=END,
        rubs=transfer,tool_deviation_mm=round(float(mag(deviation)[active].max()*1000.),3),
        pad_deviation_mm=round(float(max(errors)),3))
    return dict(stop=STOPS,passes=CONTACTS,home=SET,lift=LIFT,view=SHOW,read=READ,
                length=END,keys=score.round(5).tolist())

def stage(stride=3):
    r=body()
    table,grip=script()
    m=posture(r,table)
    arms={s:fit(r,m,s,table,grip,stride) for s in SIGN}
    data=record(r,m,table,grip)
    return r,m,arms,data

def rehearse(stride=3,out=False):
    r,m,arms,data=stage(stride)
    result=inspect(r,m)
    root=ROOT/'QA/Stride'
    np.savez(root/'Press.npz',**{s:x for s,x in arms.items()})
    if out:
        assert not sum(q['bad']+q['skew'] for q in result)
        assert m.metadata['pad_deviation_mm']<1.8
        assert m.metadata['tool_deviation_mm']<2.2
        pack(r,[m],'Woodcuts')
        write(result,'PrintJoints')
        (ROOT/'Content/River/Data/Proof.json').write_text(json.dumps(data,separators=(',',':'))+'\n')
if __name__=='__main__':
    rehearse(1,True)
