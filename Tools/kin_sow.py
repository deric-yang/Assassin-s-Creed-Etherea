"""A folded lotus leaf of grain. At the reach both hands constrain the
same grain. The casting elbow leads, then the fingers open on the rise.
Positions in the runner's bind, in metres. 60 samples per second."""
from booth_motion import *
from lion_beat import Handle
from stride_palm import collect
from scipy.optimize import least_squares
LEAF=np.array([.083,-.028,-.005])
PRESS=30
SEND=71
FREE=146

class Palm(Handle):
    def __init__(self,r,s,pad):
        super().__init__(r,s)
        self.pad=pad
    def forward(self,x,p):
        a,b,c=self.solve(x)
        arm=p+a@self.u
        palm=arm+b@self.v
        return arm,palm,palm+c@self.pad,-c@Y,c@(self.sg*X)
    def place(self,p,goal,normal,direction,prior=None,contact=143.,lock=False):
        sg=self.sg
        rest=np.array([-.04,.07,-.053,1.36,.0,.086,.12])
        base=rest if prior is None else prior
        def cost(x):
            el,hand,grip,up,forward=self.forward(x,p)
            return np.r_[(grip-goal)*contact,(up-unit(np.array(normal)))*(19. if lock else 1.637),
                     (forward-unit(np.array(direction)))*1.38,(x-rest)*[.43,.43,.43,.231,.13,.97,.93],
                     (base-x)*.496,max(0.,np.hypot(x[5],x[6])-.542)*14.,
                     min(0.,sg*el[0]-.255)*11.6,max(0.,el[1]-p[1]+.081)*6.3,
                     min(0.,hand[2]-.16)*16.,min(0.,sg*hand[0]+.135)*18.]
        lim=[1.84,1.6,1.73]
        return least_squares(cost,base,bounds=([-a for a in lim]+[.225,-1.658,-.57,-.57],lim+[2.49,1.658,.57,.57]),
                ftol=1.e-8,max_nfev=91).x
def stance(r,name,t,lead):
    m=gesture(r,name,len(t)-1)
    tilt=.093+.143*lead
    hip=m.P['pelvis']+np.c_[.037-.047*lead,-.047-.041*lead,.014+.039*lead]
    bend(r,m,hip,tilt,.045+.192*lead,-.015-.048*lead,head=.471+.08*lead)
    return m

def weights(r,s):
    m=stance(r,'Pose',np.arange(11),np.linspace(0,1,11))
    hand=Palm(r,s,LEAF if s=='l' else collect(r)[1])
    prior=None
    for pose in ((0,[.072,1.075,.382]),(0,[.031,1.1,.398]),(10,[.161,.961,.271])) if s=='l' else (
        (0,[-.186,1.139,.347]),(0,[.033,1.153,.368]),(0,[.05,1.118,.402]),
        (0,[-.299,1.08,.177]),(10,[-.134,1.14,.712])):
        j,goal=pose
        p=m.P[hand.a][j]
        v=hand.place(p,goal,Y if s=='l' else -.86*Y+.39*X,[-.7,.12,.76] if s=='l' else [.69,-.31,.7],prior,lock=s=='l')
        a,h,k,n,d=hand.forward(v,p)
        print(s,j,(goal-k).round(3),'normal',n.round(2),'angle',d.round(2),'elbow',a.round(2),'angles',v.round(2))
        prior=v

def full(r):
    t=np.arange(FREE+1)
    lead=track(t,(0,.05),(25,.208),(35,.211),(51,.021),(58,0.),(72,.738),(84,.878),(107,.236),(136,.05),(146,.05))[:,0]
    m=stance(r,'Scatter',t,lead)
    hands={'l':Palm(r,'l',LEAF),'r':Palm(r,'r',collect(r)[1])}
    # Palm height is measured at the centre of the leaf where it rests
    # on the metacarpal heads. Flex the wrist slowly while drawing back.
    left=[(0,.087,1.043,.332),(11,.079,1.056,.367),
          (23,.059,1.093,.392),(30,.051,1.095,.39),(37,.053,1.083,.381),
          (47,.121,1.051,.332),(60,.169,1.031,.282),
          (73,.169,1.003,.252),(86,.179,.996,.259),
          (106,.119,1.012,.289),(127,.099,1.036,.327),(146,.087,1.043,.332)]
    L=hands['l']
    lp=None
    ua=[]
    for j,x,y,z in left:
        q=L.place(m.P[L.a][j],np.array([x,y,z]),Y,[-.69,.04,.76],lp,contact=116.,lock=True)
        if j==FREE:q=ua[0][1:]
        ua.append([j,*q])
        lp=q
    a=track(t,*ua)
    L.export(m,a)
    _,_,tray,vertical,facing=L.forward(a,m.P[L.a])
    # The individual kernels rise ~37 mm above the leaf centre. The fingers
    # should skim the top of the pile, with the palm held above the grain.
    pile=tray+vertical*.041
    reach=pile[PRESS]
    right=[(0,-.164,1.093,.326),(9,-.135,1.121,.379),
           (17,-.061,1.174,.399),(24,.016,1.158,.379),
           (PRESS,*reach),(36,.027,1.168,.396),
           (45,-.103,1.18,.407),(53,-.204,1.096,.319),
           (58,-.256,1.013,.242),(61,-.263,.968,.269),
           (65,-.234,.951,.367),(68,-.173,1.01,.539),
           (SEND,-.107,1.123,.66),(77,-.052,1.212,.696),
           (83,-.048,1.265,.691),(91,-.091,1.192,.624),
           (103,-.187,1.048,.496),(121,-.224,1.023,.374),(136,-.176,1.084,.334),
           (FREE,-.164,1.093,.326)]
    R=hands['r']
    ua=[]
    prior=None
    for j,x,y,z in right:
        twist=smooth(37.,59.,j)*smooth(138.,94.,j)
        # An underhand scatter. Supinate from the inward pinch, then
        # turn back to shake off the last grain.
        normal=lerp(np.array([-.159,-.83,.116]),np.array([.747,.634,-.129]),twist)
        axis=lerp(np.array([.757,-.147,.725]),np.array([-.069,-.02,.87]),twist)
        u=R.place(m.P[R.a][j],[x,y,z],normal,axis,prior,contact=258. if j==PRESS else 39.)
        if j==FREE:u=ua[0][1:]
        ua.append([j,*u])
        prior=u
    aa=track(t,*ua)
    R.export(m,aa)
    _,_,crumb,_,_=R.forward(aa,m.P[R.a])
    err=100*mag(pile[PRESS]-crumb[PRESS])
    m.metadata=dict(pinch_cm=(R.pad*100).round(4).tolist(),leaf_cm=(LEAF*100).tolist(),pile_mm=41.,
                    touch=PRESS,touch_max_cm=round(float(err),5),release=SEND,vertical=float(vertical[:,1].min()))
    # Ease back through the same cradle after the final scattering.
    for k in r.names:
        w=smooth(FREE-21,FREE,t)
        m.Q[k]=mix(m.Q[k],np.tile(m.Q[k][0],(len(t),1,1)),w)
    hip=lerp(m.P['pelvis'],m.P['pelvis'][0],w[:,None])
    m.P=r.fk(m.Q,hip)
    return hands,m

def parcel(r,hand,m):
    frames=69
    t=np.arange(frames+1)
    y=gesture(r,'Unfold',frames)
    # Walk the forearms past the waist before turning the left palm up.
    grip=np.array([.227,.958,.161])
    H=hand['l']
    lift=H.place(y.P[H.a][25],grip,[.04,.926,-.462],[-.267,0,.912],contact=79.,lock=True)
    A,B,C=H.solve(lift)
    a=smooth(.5,28,t)
    b=smooth(22.,61.,t)
    phase=smooth(0.,62.,t)
    handoff={H.a:A,H.b:B,H.c:C}
    v=y.Q.copy()
    fresh={}
    for k in r.names:
        p=r.par[k]
        if not p:
            fresh[k]=v[k]
            continue
        orig=inv(v[p])@v[k]
        end=inv(m.Q[p][0])@m.Q[k][0]
        if k in handoff:
            parent=handoff.get(p,v[p][25])
            mid=inv(parent)@handoff[k]
            local=mix(mix(orig,mid,a),end,b)
        else:local=mix(orig,end,phase)
        fresh[k]=fresh[p]@local
    hip=lerp(y.P['pelvis'],m.P['pelvis'][0],phase[:,None])
    for s in SIGN:
        end='foot_'+s
        ankle=lerp(y.P[end],m.P[end][0],phase[:,None])
        goal=ankle-hip-fresh['pelvis']@r.delta['thigh_'+s]
        leg(r,fresh,s,goal,np.array([SIGN[s]*.173,-.019,1.]),.001)
        for b in [end,'ball_'+s]:
            if b in fresh:fresh[b]=mix(y.Q[b],m.Q[b][0],phase)
    y.Q=fresh
    y.P=r.fk(fresh,hip)
    y.metadata=dict(belt=25,wait=frames)
    return y

def play():
    r=body()
    hands,m=full(r)
    p=parcel(r,hands,m)
    return r,[p,m]
def send():
    r,bank=play()
    allrows=[]
    for m in bank:allrows+=inspect(r,m)
    assert not sum(row['bad']+row['skew'] for row in allrows)
    assert bank[1].metadata['touch_max_cm']<.06
    pack(r,bank,'PondWalk')
    write(allrows,'OfferJoints')
    m=bank[-1]
    # UE component basis, anatomical left / forward / up, in cm.
    cfg={'at':PRESS,'send':SEND,'end':FREE,'lift':69}
    for key,v in [('pad',collect(r)[1]),('tray',LEAF),('where',m.P['hand_r'][SEND]+m.Q['hand_r'][SEND]@collect(r)[1])]:
        cfg[key]=(v[[0,2,1]]*100.).round(5).tolist()
    (ROOT/'Content/River/Data/Marsh.json').write_text(json.dumps(cfg,indent=1)+'\n')
if __name__=='__main__':send()
