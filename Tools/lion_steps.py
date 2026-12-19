"""Score for the Wu brothers. Grounded shoes except for two ballistic
flights. Local coordinates follow the performer's own skeleton in metres.
Additional head, jaw and grip tracks use the same 60 Hz timing as the cast.
"""
from booth_motion import *
from scipy.spatial.transform import Rotation
from pathlib import Path
from scipy.interpolate import CubicSpline
RAD=np.pi/180.
N=690
def spring(t,a,b):
    return 4.905*np.maximum((t-a)*(b-t),0.)
def wave(t,a,b):
    return smooth(a,b,t)*smooth(2*b-a,b,t)
def carrying(r,label,n=N):
    # One neutral breath rather than a modulo jump in an ungated rest.
    m=r.read("Rest")
    q={k:np.repeat(x[0,None],n+1,0) for k,x in m.Q.items()}
    return place(r,q,np.repeat(m.P['pelvis'][0,None],n+1,0),label,np.arange(n+1)/60.)
def points(v):return np.asarray(v)[...,[0,2,1]]*100.
def orientation(q):
    w=q[:,[0,2,1]][:,:,[0,2,1]]
    return Rotation.from_matrix(w).as_quat()
def unbend(r,m,hip,tilt,yaw,roll,height,forward,drift,strong=False):
    q=m.Q
    for k,f in (('pelvis',.56),('spine_01',.83),('spine_02',.94),('spine_03',1.),
                ('clavicle_l',1.),('clavicle_r',1.),('neck_01',.85),('Head',.72)):
        q[k]=turn(1,yaw*f)@turn(2,roll*f)@turn(0,tilt*f)@q[k]
    # Plant from the measured offset on this rig. The front performer
    # flexes the leading knee outwards on landing. Do not alter bind lengths.
    for s,sg in SIGN.items():
        ankle=m.P['foot_'+s].copy()
        ankle[:,0]+=sg*(.075 if strong else .042)+drift
        ankle[:,1]+=height
        ankle[:,2]+=forward
        source=hip+q['pelvis']@r.delta['thigh_'+s]
        pole=mul(turn(1,.337*sg+.213*yaw),np.repeat(Z[None],m.n,0))
        leg(r,q,s,ankle-source,pole,.0042)
    m.P=r.fk(q,hip)
def stance(t):
    # Twenty-three beats. Wake, peer from both sides, search under the
    # ball, follow it in the air, then return with a low bow.
    return track(t,
        # seconds, depth, lift, turn, tilt, bank, jaw, ear, lids (0 shut)
        (0.,    .94,.00, -5, 25,  0,  1, 22,  0),
        (.17,  1.0,.00, -4, 29,  1,  2, 28, 10),
        (.39,  .48,.28, -1,  3, -2,  8,-12, 90),
        (.67,  .23,.49, 12,-13, -9, 21,-28,105),
        (.87,  .28,.36,  7, -5, -2, 12,  9, 28),
        (1.12, .23,.46, -6,  2, 12,  4,-14,102),
        (1.37, .45,.52,-17, -5, 18, 14, 11,100),
        (1.54, .24,.48,-13,-11,  8, 16,-13, 99),
        (1.89, .28,.45, 16,-12,-13, 11, -8, 97),
        (2.09, .27,.51, 24, -5,-18,  2, 19, 88),
        (2.35, .37,.39, 22, -6,-12, 12,-21, 95),
        (2.64, .36,.34,  4, -1, 11,  3,-12, 75),
        (2.92, .59,.23,-23,  9,  6, 11,  8, 96),
        (3.24, .71,.12,-15, 21,  2,  6, 25, 43),
        (3.52, .64,.22, 10, 19,-10, 14, -6, 96),
        (3.9,  .39,.48, 24, -4, -8,  1,-16, 62),
        (4.15, .19,.76,  8,-13, -3, 13,-21,105),
        (4.44, .56,.28, -9, -2, 15,  4, 21, 74),
        (4.77, .8, .12,-16, 10,  4,  1, 26,  3),
        (4.9,  .45,.38,-10, -5,  1,  6, 12, 68),
        (5.03, .10,.62,  2,-15,  1, 11,-22,100),
        (5.27, .29,.91,  6, -7,-13, 25,-29,110),
        (5.49, .09,.72,  4,  6, -8, 15,-17, 91),
        (5.68, .81,.31, -3, 15, 10,  3, 19, 25),
        (5.99, .33,.46,-19, -7, 17, 11,  8,101),
        (6.29, .24,.61,-25,-13,  6, 21,-18, 93),
        (6.6,  .31,.61,-13,-17,-12,  6,  8, 88),
        (6.96, .55,.44, 13,-15, -3,  3, 12, 94),
        (7.28, .64,.42, 15, -9, 11, 10,-14, 77),
        (7.51, .31,.55, 29, -6, -1,  4,  8, 86),
        (7.83, .34,.48, 18,  5,-17, 16,-13, 88),
        (8.21, .59,.32, -6, 16,  6,  2,  8, 45),
        (8.48, .89,.14, -6, 18,  9,  1, 28, 10),
        (8.67, .15,.65,-10, -8,  1, 13, -3,101),
        (8.89, .31,.96, -2,-19, -8, 23,-21,106),
        (9.09, .13,.81,  8,  3,-13,  8, -9,102),
        (9.31, .79,.28, -1, 19,  3,  2, 23,  0),
        (9.55, .24,.47, 13, -1, 13, 11,-24, 97),
        (9.89, .15,.54, 19,-16,-16, 15,-16,100),
        (10.27,.36,.42,  3,-14,  2,  5,  5, 91),
        (10.54,.83,.19,  4, 23,  0,  2, 22, 14),
        (10.81,.66,.21,  2, 15, -5,  3, -3, 82),
        (11.1, .39,.30,-12,  7,  8,  3, 16, 72),
        (11.42,.94,.00, -5, 25,  0,  1, 22,  0),
        (11.5, .94,.00, -5, 25,  0,  1, 22,  0))
def roll(t):
    y=.304*(smooth(5.,5.5,t)-smooth(8.667,9.1,t))
    z=spring(t,5.,5.5)+spring(t,8.667,9.1)
    return y,z

def feet(r,m,ground):
    h=[]
    for s in SIGN:
        p=r.skin(m,r.sock[s][::11])
        h.append(p[...,1].min(1))
    a=(np.array(h)-ground)*100
    return np.round([a.min(),a.max()],3).tolist()
def first():
    r=body('Hauler')
    m=carrying(r,'Arouse')
    t=m.time;Q=m.Q
    bend,lift,turns,pitch,bank,mouth,ear,wide=stance(t).T
    y,z=roll(t)
    x=.002*t
    sway=.096*(turns/29.)-.011
    hip=m.P["pelvis"]+np.c_[sway,z-.048-.305*bend,y-.135*bend+.015*lift]
    unbend(r,m,hip,.032+.806*bend,.33*RAD*turns,.396*RAD*bank,z,y,x*0,True)
    # Pivot *between* the dancer's temples, with two fixed rattan handles
    # reached from below. Solve both elbows after the spine has rolled.
    yaw=turns*RAD
    frame=turn(1,yaw)@turn(0,pitch*RAD)@turn(2,RAD*bank)
    gimbal=m.P['Head']+np.c_[.056*np.sin(yaw)-.055*bank*RAD,.068+.315*lift,.079+.02*bend+.019*lift]
    # Keep the handle away from the shoulder when the dancer tilts the
    # heavy side of the head down. Raising the mask costs vertical reach.
    extra=t*0.
    for s,sg in SIGN.items():
        d=gimbal+frame@np.array([sg*.257,-.20,.111])-m.P['upperarm_'+s]
        need=np.sqrt(np.maximum(0.,.249**2-(d[:,:2]**2).sum(1)))-d[:,2]
        extra=np.maximum(extra,need)
    gimbal[:,2]+=ease(extra,2.)+.012
    errors={}
    for s,sg in SIGN.items():
        grip=gimbal+frame@np.array([sg*.257,-.20,.111])
        arm=np.array([sg*.073,-.409,-.326])
        wrist=grip-np.array([0.,.05,.027])
        armature='hand_'+s
        basis=np.array([sg*.098,.005 if s=='l' else .009,-.012])
        # Preserve supination under the frame when the mask rises.
        for j in range(16):
            elbow(r,Q,s,wrist-m.P['upperarm_'+s],arm,None,roll=.122)
            wrist=lerp(wrist,grip-Q[armature]@basis,.783)
        m.P=r.fk(Q,hip)
        errors[s]=round(mag(m.P[armature]-wrist).max()*100,4)
    crest=m.P['spine_03']+np.array([0,.26,-.093])
    # The upper back remains covered even when the mask rises above the head.
    back=m.P['Head']+np.array([0,.323,-.082])
    torso=np.c_[m.P['Head'][:,0],np.maximum(crest[:,1],back[:,1]),m.P['spine_02'][:,2]-.158]
    # One eye closes independently, a deliberate reply to the child.
    wink=wave(t,1.19,1.343)+wave(t,9.704,9.9)
    q=track(t,(0.,0.),(.48,6.),(1.,-4.),(1.42,-12.),(2.01,11.),(2.96,-13.),
        (3.45,2.),(3.95,12.),(4.4,-11.),(5.45,-4.),(6.3,15.),(7.38,-14.),(8.81,-3.),(9.4,12.),(10.,-13.),(11.,-6.),(11.5,0.))[:,0]
    pulses=np.c_[mouth,ear,q,wide,wide*(1.-wink)]
    m.metadata=dict(sole=feet(r,m,z),prop_cm=errors,origin='Wu brothers, forward grips and two ballistic jumps',takeoff=[5.,8.667])
    return r,m,np.c_[points(gimbal),orientation(frame),points(torso),points(hip),pulses]
def second():
    r=body('Runner')
    m=carrying(r,'Flourish')
    t=m.time
    delay=np.clip(t-.079*smooth(11.5,11.,t),0,11.5)
    bend,lift,turns,pitch,bank,mouth,ear,wide=stance(delay).T
    y,z=roll(delay)
    sway=.126*turns/29.
    hip=m.P['pelvis']+np.c_[sway,z-.074-.15*bend,y-.068*bend+.05]
    unbend(r,m,hip,.925+.422*bend,RAD*(.28*turns),.26*RAD*bank,z,y,0.,True)
    # The rear dancer dips under the satin. His hands take the two inner
    # loops sewn to the underbelly of the costume.
    for s,sg in SIGN.items():
        target=m.P['upperarm_'+s]+np.c_[.024-sg*.025+.015*bank*RAD,-.177+.122*lift,.314+.054*lift]
        elbow(r,m.Q,s,target-m.P['upperarm_'+s],np.array([sg*.069,-.293,-.33]),roll=.09)
    m.P=r.fk(m.Q,hip)
    back=m.P['Head']+np.array([0.,.366,-.088])
    waist=m.P['spine_01']+np.array([0.,.37,-.151])
    root=m.P['pelvis']+np.array([0.,.12,-.256])
    # The last silk ring hangs just beyond the second dancer's sash.
    wrist=(m.P['hand_l']+m.P['hand_r'])*.5
    m.metadata=dict(sole=feet(r,m,z),origin='Rear grips on fabric, two delayed ballistic jumps')
    return r,m,np.c_[points(back),points(waist),points(root),points(wrist)]
