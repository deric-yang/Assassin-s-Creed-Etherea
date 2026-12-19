"""Low sill step-on. Coordinates are relative to the near rail.
Use the crossing and recovery from CMU 01_12, re-solve a two-hand
support one waist high and a left toe landing on a narrow surface.
"""
from stride_bank import *

def vault(r):
    x=np.arange(53)/52.
    u=curve(x,(0,.158),(.18,.292),(.4,.367),(.562,.513),(.74,.719),(1.,1.))[:,0]
    t,Q=gather(r,u)
    capsule=Z*(-.43+.52*smooth(.653,.971,x))[:,None]+Y*(1.05*smooth(.013,.672,x)-.128*smooth(.876,1.,x))[:,None]
    hip=curve(x,(0.,0.,.046,-.455),(.122,.008,-.058,-.456),(.252,.038,-.037,-.386),
            (.383,.076,.094,-.321),(.522,.12,.286,-.266),(.617,.094,.502,-.182),
            (.709,.067,.661,-.087),(.848,.025,.825,.024),(.964,.013,.963,.083),(1.,.01,.974,.094))
    bend=curve(x,(0,.307),(.128,.61),(.223,.824),(.384,1.019),(.536,1.154),(.666,.954),
              (.764,.625),(.913,.293),(1,.128))[:,0]
    angle=curve(x,(0,-.082),(.226,.133),(.439,.311),(.617,.303),(.759,.096),(.926,-.121),(1.,0))[:,0]
    for j,a,b,c in [('pelvis',.691,1.,.093),('spine_01',.88,.9,.06),('spine_02',1.,.75,.07),('spine_03',1.084,.64,.125),
                    ('neck_01',.75,.44,-.184),('Head',.65,.3,-.233)]:
        k=rv(Q[j]);k-=k.mean(axis=0)
        Q[j]=turn(1,angle*b)@turn(0,bend*a+c*smooth(.93,.31,x))@rot(k*[.314,.36,.32])
    for s,d in SIGN.items():
        Q['clavicle_'+s]=Q['spine_03']@turn(2,d*(.067-.216*smooth(.162,.51,x)))@turn(1,-d*(.07+.223*smooth(.71,.38,x)))
    p=r.fk(Q,hip)
    for s,d in SIGN.items():
        left=s=='l'
        # Reach, support and separate the releases before the high knee.
        phase=curve(x,(0,.19),(.24,.26),(.383,.31),(.461,.383),(.538,.504),(.704,.727),(.891,.891),(1.,1.))[:,0]
        palm_press(r,Q,p,s,phase)
        if left:
            ankle=curve(x,(0,.137,-.832,-.394),(.138,.137,-.832,-.394),
                  (.27,.221,-.654,-.325),(.386,.315,-.331,-.243),
                  (.488,.443,-.018,-.227),(.572,.391,.187,-.157),
                  (.661,.26,.157,.027),(.726,.208,.0865,.071),(1.,.208,.0865,.071))
            aim=smooth(.173,.371,x)*smooth(.663,.47,x)
            out=smooth(.218,.477,x)*smooth(.858,.571,x)
        else:
            ankle=curve(x,(0,-.149,-.832,-.519),(.269,-.149,-.832,-.519),
                  (.366,-.17,-.72,-.481),(.528,-.172,-.445,-.391),
                  (.66,-.207,-.107,-.229),(.739,-.256,.128,-.214),
                  (.835,-.197,.174,-.064),(.967,-.151,.0865,.051),(1.,-.151,.0865,.051))
            aim=smooth(.264,.434,x)*smooth(.899,.663,x)
            out=.54*smooth(.51,.719,x)*smooth(.95,.792,x)
        pole=unit(np.c_[d*(.177+.925*aim+.395*out),.194+.188*out,1.-.398*aim])
        target=ankle-p['thigh_'+s]
        leg(r,Q,s,target,pole)
        f='foot_'+s
        q=yaw(d*(.142+.192*aim+.316*out)-skews(r,s))@turn(0,aim*.734)
        Q[f]=Q['calf_'+s]@lim_q(inv(Q['calf_'+s])@q,1.15)
        Q['ball_'+s]=Q[f]@turn(0,-.112*aim)
    m=place(r,Q,hip-capsule+Y*.922,'Vault',np.arange(len(x))/FPS)
    m.metadata=dict(t.meta,adaptation='low rail, grounded compression and spring to one leading sole',
        offsets_cm=[43,0,9],contact='left boot lifts first, two palms support, then right hand releases')
    m.capsule=capsule
    return m
