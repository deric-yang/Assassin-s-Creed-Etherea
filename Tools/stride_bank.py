"""Pull-up and a shallow step out of the river.
Coordinates in the pull-up are measured from the edge. The animated
centre of mass crosses the lip before the collision capsule can.
"""
from scipy.interpolate import PchipInterpolator
from stride_cliff import *
def curve(u,*keys):
    pair=np.array(keys)
    return PchipInterpolator(pair[:,0],pair[:,1:],axis=0)(u)
def gather(r,x):
    # Final reach towards the bar, tuck and recovery from 01_12. Use
    # the source orientation to retain variation along the spinal chain.
    t=observed('01_12',np.interp(x,[0.,.41,.63,1.],[1906.,2050.,2093.,2176.]),direction=3.06)
    Q=upper_body(r,t,1,False)
    return t,Q
def palm_press(r,Q,p,s,x):
    # Plan a contact patch using the actual skinned lower palm. Avoid a
    # moving grip when the shoulder passes directly over a planted wrist.
    # Keep the upper arm outboard and the forearm on its flexion branch.
    d=SIGN[s]
    left=s=='l'
    h='hand_'+s;a='upperarm_'+s
    q=axes(d*unit(np.array([-d*.294,.04,1.])),Y)
    palm=(r.v[r.weight([h])>.58]-r.P[h])@q.T
    z=.002-palm[:,1].min()
    pin=np.array([d*(.367 if left else .311),z,.062])
    early=.398 if left else .326
    free=curve(x,(.0,*pin),(.29,*pin),(.445,d*.36,.083,.08),(.606,d*.463,.287,.18 if left else .414),
            (.813,d*.342,.594,.219 if left else .665),(1.,d*.31,.924,.631))
    unlock=smooth(early,early+.192,x)
    v=lerp(pin,free,unlock[:,None])
    # Roll from the heel of the palm to the pads before lifting.
    rise=smooth(early-.012,early+.082,x)*(1.-smooth(early+.084,early+.166,x))
    v[:,1]+=(.0105 if left else .0056)*rise
    shoulder=p[a]
    toward=v-shoulder
    length=mag(toward)
    # Maintain a soft elbow before and after crossing.
    lo=.181;hi=.518
    taper=lambda x,k:k*np.logaddexp(0.,x/k)
    size=lo+taper(length-lo,.008)-taper(length-hi,.014)
    goal=unit(toward)*size[:,None]
    bias=unit(np.c_[d*(.75-.362*unlock),-.346-.17*unlock,-1.06+.38*unlock])
    bind_arm(r,Q,s,goal,bias)
    base=Q[h].copy()
    amount=1.-smooth(early-.03,early+.235,x)
    anatomical_hand(r,Q,s,mix(base,np.broadcast_to(q,base.shape),amount),1.13)

def rise(r):
    x=np.linspace(0.,1.,71)
    t,Q=gather(r,x)
    # Match URiverTraverse::StepOver. At the rim, both hands come over
    # the coping. Lead with a raised knee and push on the other toe.
    capsule=Z*(-.43+.92*smooth(.653,.971,x))[:,None]+Y*(-.75+1.8*smooth(.013,.672,x)-.128*smooth(.876,1.,x))[:,None]
    hip=curve(x,(0,.006,-.71,-.469),(.167,.014,-.444,-.48),(.28,.05,-.164,-.424),
        (.415,.086,.126,-.368),(.54,.116,.347,-.269),(.64,.086,.543,-.101),
        (.754,.043,.73,.127),(.88,-.008,.875,.349),(.976,-.002,.972,.473),(1.,0,.974,.492))
    bend=curve(x,(0,.195),(.212,.52),(.428,1.03),(.573,1.07),(.737,.718),(.91,.303),(1,.11))[:,0]
    turn_in=curve(x,(0,.05),(.24,.101),(.47,.367),(.58,.41),(.74,.143),(.89,-.169),(1.,0))[:,0]
    for j,a,b,c in [('pelvis',.716,1.,.14),('spine_01',.895,.9,.08),('spine_02',1.,.75,.07),('spine_03',1.096,.64,.126),
                    ('neck_01',.75,.44,-.196),('Head',.65,.3,-.261)]:
        k=rv(Q[j]);k-=k.mean(axis=0)
        Q[j]=turn(1,turn_in*b)@turn(0,bend*a+c*(1.-smooth(.4,.93,x)))@rot(k*[.314,.36,.32])
    for s,d in SIGN.items():
        Q['clavicle_'+s]=Q['spine_03']@turn(2,d*(.067-.222*smooth(.15,.51,x)))@turn(1,-d*(.07+.223*smooth(.72,.36,x)))
    p=r.fk(Q,hip)
    for s,d in SIGN.items():
        left=s=='l'
        palm_press(r,Q,p,s,x)
        # Leading boot clears the edge while the trailing leg loads.
        if left:
            ankle=curve(x,(0,.201,-1.079,-.153),(.208,.238,-.779,-.169),
                (.353,.334,-.291,-.207),(.484,.463,.118,-.202),(.566,.411,.225,.048),
                (.644,.31,.091,.244),(.73,.243,.084,.38),(1.,.179,.0865,.43))
            height=smooth(.42,.70,x)
            out=smooth(.27,.52,x)*(1.-smooth(.6,.88,x))
        else:
            ankle=curve(x,(0,-.186,-1.39,-.191),(.208,-.213,-1.024,-.199),(.4,-.184,-.684,-.161),
                    (.595,-.173,-.435,-.219),(.704,-.159,-.092,-.185),(.796,-.281,.181,-.118),
                    (.882,-.198,.178,.191),(.982,-.161,.0865,.531),(1.,-.161,.0865,.531))
            height=smooth(.69,.923,x)
            out=smooth(.58,.73,x)*(1.-smooth(.752,.87,x))*.45
        pole=unit(np.column_stack([d*(1.05-.888*height+.56*out),.26+.123*out,.701+.309*height]))
        target=ankle-p['thigh_'+s]
        leg(r,Q,s,target,pole)
        f='foot_'+s
        q=yaw(d*(.356-.26*height+.289*out)-skews(r,s))@turn(0,(1.-height)*.731)
        Q[f]=Q['calf_'+s]@lim_q(inv(Q['calf_'+s])@q,.974)
        Q['ball_'+s]=Q[f]@turn(0,-.112*(1.-height))
    m=place(r,Q,hip-capsule+Y*.922,'Crown',np.arange(len(x))/FPS)
    m.metadata=dict(t.meta,adaptation='hands over coping, mantle, load lead foot',offsets_cm=[43,75,48],
                    contact='two separate palm supports against the coping, right releases first')
    m.capsule=capsule
    return m
def shallow(r):
    x=np.linspace(0.,1.,50)
    t=observed('14_35',np.interp(x,[0.,.49,1.],[364.,461.,547.]),direction=-2.983)
    Q=upper_body(r,t,0,False)
    H=curve(x,(0,0.,.921,-.023),(.246,.032,.786,.022),(.477,.046,.859,.112),(.724,.023,.917,.224),(1.,.0,.977,.0))
    for j,a in zip(('pelvis','spine_01','spine_02','spine_03','neck_01','Head'),(.183,.212,.271,.326,.15,.014)):
        v=rv(Q[j]);v-=v.mean(0)
        Q[j]=turn(0,a*(1.-smooth(.402,1.,x)))@rot(v*.675)
    for s,d in SIGN.items():
        Q['clavicle_'+s]=Q['spine_03']@turn(2,-d*.074)@turn(1,-d*.813*.23)
        w=(1.-smooth(.224,.862,x))
        aim=np.column_stack([d*(.131+.124*w),-.493+.341*w,.174+.071*w+.158*d*np.sin(x*np.pi)])
        elbow(r,Q,s,aim)
        Y0=smooth(.19,.707,x) if d>0 else smooth(.582,.942,x)
        p=curve(x,(0,d*.146,-.03,-.229),(.31,d*.169,.135,.231 if d>0 else -.22),(.59,d*.165,.177,.387 if d>0 else -.157),(.83,d*.149,.096,.079 if d>0 else -.15),(1.,d*.145,.084,-.037))
        v=p-H-Q['pelvis']@r.delta['thigh_'+s]
        leg(r,Q,s,v,np.array([d*.297,.12,1.]))
        Q['foot_'+s]=Q['ball_'+s]=yaw(d*.143-skews(r,s))@turn(0,(1.-Y0)*.74)
    m=place(r,Q,H,'Wade',np.arange(len(x))/FPS)
    m.metadata=dict(t.meta,adaptation='low stone tread')
    return m
def review(tag='Bank1',joints=False):
    from stride_studio import Studio,Image,ImageDraw
    w=262;h=363
    r=Rig('FerryRunner','Rover')
    studio=Studio(r,w,h)
    out=Image.new('RGB',((w+1)*7,(h+1)*2),'#101d21')
    for j,m in enumerate((rise(r),shallow(r))):
        print(m.clip,[(q['side'],q['limb'],round(q['high']),round(q['low']),round(q['tip']),q['opposite']) for q in check(r,m)])
        print('turn',sorted([(int(np.rad2deg(mag(rv(inv(q[1:])@q[:-1]))).max()),k)for k,q in m.Q.items()],reverse=True)[:6])
        for col,x in enumerate([.075,.251,.394,.522,.643,.761,.925]):
            i=round((m.n-1)*x)
            centre=m.P['pelvis'][i].copy()
            centre[1]=.843
            scale=2.55
            v=studio.render(m,i,angle=90. if j==0 else 119.,pitch=0 if j==0 else 12.,height=scale,centre=centre,joints=joints)
            if j==0:
                d=ImageDraw.Draw(v,'RGBA')
                centre+=m.capsule[i]-Y*.922
                a=round(w*.5+h*centre[2]/scale);b=round(h*.5+h*centre[1]/scale)
                if a>0 and b<h:d.rectangle((0.,b,a,h),fill=(148,218,217,95))
            out.paste(v,((w+1)*col,j*(h+1)))
    out.save(CACHE/(tag+'.jpg'),quality=96)
    studio.close()
if __name__=='__main__':review()
