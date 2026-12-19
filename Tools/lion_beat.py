"""A drummer reaches with the whole body. Solve a few articulations per
performer, then interpolate in joint space so no elbow can hyperextend.
The mallet always passes through the web of the bound grip.
"""
from lion_steps import *
from scipy.optimize import least_squares
from scipy.interpolate import PchipInterpolator
def grab(s):
    return np.array([SIGN[s]*.098,.005 if s=='l' else .009,-.012])
class Handle:
    def __init__(self,r,s):
        self.r=r
        self.s=s
        self.sg=SIGN[s]
        self.a='upperarm_'+s
        self.b='lowerarm_'+s
        self.c='hand_'+s
        self.u=r.delta[self.b]
        self.v=r.delta[self.c]
        self.f=unit(np.cross(self.u,Z))
        self.align=between(self.v,self.u)
        self.axis=unit(self.v)
        from stride_handle import mallet
        self.pad=mallet(s) if r.name=='FerryRunner' else grab(s)
        ref=carrying(r,'None',5)
        elbow(r,ref.Q,s,np.array([[self.sg*.105,-.23,.276]]*6),np.array([self.sg*.33,-.44,-.06]))
        self.base=ref.Q[self.a][0]
    def solve(self,x):
        a=rot(x[...,:3])@self.base
        b=a@rot(x[...,3,None]*self.f)@self.align@rot(x[...,4,None]*self.axis*self.sg)
        c=b@turn(1,-self.sg*x[...,5])@turn(2,-self.sg*x[...,6])
        return a,b,c
    def mark(self,x,p,length=.275):
        a,b,c=self.solve(x)
        el=p+a@self.u
        hand=el+b@self.v
        grip=hand+c@self.pad
        rod=c@Z
        return el,hand,grip,rod,grip+rod*length
    def fit(self,p,tip,pitch,lat=.29,prior=None,length=.275):
        sg=self.sg
        rest=np.array([-.05*sg,0.,-.05*sg,1.48,1.03,.13,.04])
        base=rest if prior is None else prior
        v=unit(np.array([-sg*lat,np.sin(pitch),np.cos(pitch)]))
        def cost(x):
            el,hand,grip,axis,bat=self.mark(x,p,length)
            return np.r_[ (bat-tip)*np.array([64.,152.,65.]),
                         (axis-v)*1.733, (x-rest)*[.4,.46,.55,.343,.263,.62,.65],
                         max(0.,np.hypot(x[5],x[6])-.511)*13.,
                         min(.0,sg*el[0]-.257)*5.8, min(.0,sg*hand[0]-.085)*12.,
                         min(.0,el[2]+.16)*4., max(0.,el[1]-p[1]+.045)*4.,
                         min(0.,grip[1]-.999)*17.,
                         (x-base)*.528]
        limit=[1.21,1.33,1.46]
        return least_squares(cost,base,bounds=([-k for k in limit]+[.24,.435,-.53,-.53],limit+[2.44,1.388,.53,.53]),
                             ftol=1.e-7,max_nfev=64).x
    def export(self,m,x):
        m.Q[self.a],m.Q[self.b],m.Q[self.c]=self.solve(x)
        m.P=self.r.fk(m.Q,m.P['pelvis'])
        return self.mark(x,m.P[self.a])
def beat_bones(r,label,n,e,d,bank,bodydip):
    m=carrying(r,label,n)
    hip=m.P['pelvis']+np.c_[.02*bank,-e-.043*bodydip,.019+.036*bodydip]
    bend(r,m,hip,.089+.147*bodydip,.081*bank,bank*.041,head=.181+.164*bodydip)
    return m
def trial(name):
    r=body(name)
    m=beat_bones(r,'Test',10,.044,None,np.linspace(0,1,11),np.linspace(0,1,11))
    for side,sg in SIGN.items():
        h=Handle(r,side)
        prior=None
        for i,u,pitch in [(0,1.16,.11),(0,1.489,.92),(10,.972,-.172),(9,1.084,.028)]:
            p=m.P[h.a][i]
            tip=np.array([sg*.125,u,.591 if name=='FerryRunner' else .514])
            x=h.fit(p,tip,pitch,prior=prior)
            el,hand,grip,rod,bat=h.mark(x,p)
            print(name,side,i,'error',(100*(bat-tip)).round(1),'rod',rod.round(2),'grip',grip.round(2),'x',x.round(2))
            prior=x

def session(r):
    actor=r.name
    guest=actor=='FerryRunner'
    d=.602 if guest else .531
    # Fingers circle the stick at the measured centre of each grip.
    # 320 mm between the two hands, plus the natural lateral draw.
    n=43
    bake={s:Handle(r,s) for s in SIGN}
    palm={}
    rest=beat_bones(r,'BeatHold',6,.055,d,np.zeros(7),np.full(7,.241))
    for s,h in bake.items():
        g=np.array([h.sg*.118,1.177,d-.023])
        palm[s]=h.fit(rest.P[h.a][0],g,.27,.48)
        h.export(rest,np.repeat(palm[s][None],7,0))
    rest.metadata=dict(grip='Bind of the two sticks, both hands ready')
    bank=[rest]
    for play in ('r','l'):
        sg=SIGN[play]
        t=np.arange(n+1)
        b,w=track(t,(0,.241,.0),(6,.174,.157),(12,.066,.33),(18,.491,.745),(22,1.,1.),(23,.989,.982),
            (29,.627,.634),(37,.285,.121),(43,.241,.0)).T
        m=beat_bones(r,'Beat'+play.upper(),n,.055,d,sg*w,b)
        measures={}
        for s,h in bake.items():
            active=s==play
            moving=((7,1.274,-.038,.46),(13,1.415,-.084,.77),(17,1.318,-.035,.57),
                    (22,.972,-.005,-.13),(25,1.06,-.011,.013),(31,1.215,-.024,.322)) if active else (
                    (9,1.093,-.048,.14),(20,1.242,-.049,.358),(29,1.197,-.027,.193))
            samples=[[0,*palm[s]]]
            for frame,y,z,pitch in moving:
                g=np.array([h.sg*(.118 if active else .143),y,d+z])
                x=h.fit(m.P[h.a][frame],g,pitch,.47,prior=np.array(samples[-1][1:]))
                samples.append([frame,*x])
            samples.append([n,*palm[s]])
            x=track(t,*samples)
            el,hand,grip,rod,bat=h.export(m,x)
            height=100.*(bat[:,1]-.972)
            measures[s]=dict(strike=bool(active),height_cm=round(float(height.min()),4),sample=int(height.argmin()),
                lift_cm=round(height.max(),2),drift_cm=round(100.*np.linalg.norm(bat[22,[0,2]]-[0.,d]),3),
                overhang_cm=round(100.*hand[:,1].min()-94.,2))
        m.metadata=dict(instrument=actor,offset=d,touch=22,hands=measures)
        bank.append(m)
    if guest:
        # Pick both resting sticks off the skin. The clip plays backwards
        # on the way out, so the two sticks genuinely return to the stand.
        frame=34
        n=61
        t=np.arange(n+1)
        b=track(t,(0,.0),(21,.73),(34,1.),(44,.68),(56,.241),(61,.241))[:,0]
        m=beat_bones(r,'TakeSticks',n,.055,d,np.zeros(n+1),b)
        loc={}
        place={}
        orig=carrying(r,'Void',n)
        mixin=smooth(.0,float(frame),t)
        for s,h in bake.items():
            g=np.array([h.sg*.128,.972,d+.025])
            x=h.fit(m.P[h.a][frame],g,-.183,.45,prior=palm[s])
            track_x=track(t,(0,*x),(frame,*x),(57,*palm[s]),(61,*palm[s]))
            el,hand,grip,rod,bat=h.export(m,track_x)
            loc[s]=np.round(np.r_[points(grip[frame]),points(rod[frame])*.01],5).tolist()
            place[s]=round(float(np.abs(bat[frame,1]-.972))*100.,4)
        # Recompute using a clean reference for the beginning of the reach.
        Q0=carrying(r,'Void',n).Q
        fresh={'root':Q0['root']}
        for k in r.names:
            if k=='root':continue
            p=r.par[k];ab=inv(Q0[p])@Q0[k];end=inv(m.Q[p])@m.Q[k]
            fresh[k]=fresh[p]@mix(ab,end,mixin)
        m.Q=fresh
        m.P=r.fk(fresh,lerp(orig.P['pelvis'],m.P['pelvis'],mixin[:,None]))
        m.metadata=dict(touch=frame,tips=loc,surface=place)
        bank.append(m)
    return bank

def silk():
    # Lead the lion by rather less than half a beat. The pearl actually
    # rides the stick, even while the acrobat counterbalances on the left.
    r=body('SilkDyer')
    m=carrying(r,'LeadSun')
    t=m.time
    bend,lift,turns,pitch,bank,mouth,ear,wide=stance(t).T
    keys=np.array([
        [0.,   .03,1.38,.81],[.22, .10,1.44,.77],[.55,.10,1.73,.84],
        [.81, -.11,1.78,.86],[1.20,.37,1.57,.93],[1.48,.22,1.72,.88],
        [1.89,-.35,1.69,.792],[2.31,-.19,1.58,.873],[2.75,.35,1.25,.891],
        [3.05,.43,1.12,.812],[3.46,-.217,1.19,.894],[3.92,-.348,1.7,.81],
        [4.22,.021,1.84,.744],[4.52,.331,1.47,.94],[4.82,.372,1.21,.85],
        [5.11,.061,1.904,.733],[5.36,-.076,1.95,.66],[5.67,.1,1.67,.87],
        [6.06,.411,1.51,.912],[6.49,.33,1.68,.91],[6.84,-.162,1.762,.866],
        [7.21,-.35,1.51,.766],[7.68,-.266,1.56,.895],[7.91,.11,1.4,.9],
        [8.29,.39,1.086,.786],[8.52,.283,1.372,.84],[8.83,.138,1.945,.685],
        [9.14,-.263,1.726,.736],[9.43,-.03,1.576,.882],[9.74,-.209,1.79,.811],
        [10.18,.032,1.37,.91],[10.513,.147,1.117,.798],[10.94,.32,1.47,.882],
        [11.22,.035,1.39,.818],[11.5,.03,1.38,.81]])
    p=track(t,*keys)
    yaw=p[:,0]*1.018+.163
    bank=p[:,0]*-.217
    hip=m.P['pelvis']+np.c_[p[:,0]*.158,-.051-bend*.143,.016-.058*bend]
    unbend(r,m,hip,.131+.253*bend,yaw,bank,0.,0.,0.)
    ref=np.c_[.222-yaw*.24,-.191-.055*lift,.049-yaw*.29]
    elbow(r,m.Q,'l',ref,np.array([.251,-.29,-.287]),roll=.18)
    h=Handle(r,'r')
    poses=[]
    prior=None
    for tc,x,z,y in keys:
        i=round(tc*60)
        a=h.fit(m.P[h.a][i],np.array([x,z,y]),(z-1.13)*1.144,.32+x,prior=prior,length=.64)
        poses.append([tc,*a])
        prior=a
    poses[-1]=[11.5,*poses[0][1:]]
    u=ease(track(t,*poses),2.19)
    u[0]=u[-1]=(u[-1]+u[0])*.5
    h.export(m,u)
    el,hand,base,rod,pearl=h.mark(u,m.P[h.a],.64)
    m.metadata=dict(rod_cm=64,offset=points(h.pad).tolist(),orig='Pearl hand-held on a split bamboo pole')
    return r,m,np.c_[points(base),points(pearl)]
def save_score():
    r1,m1,front=first()
    r2,m2,rear=second()
    r3,m3,lead=silk()
    r4=body('Baker');r5=body('FerryRunner')
    keeper=session(r4)
    player=session(r5)
    allrows=[]
    for r,bank in [(r1,[m1]),(r2,[m2]),(r3,[m3]),(r4,keeper),(r5,player)]:
        rows=[]
        for m in bank:
            rows.extend(inspect(r,m))
            if m.clip in ('BeatR','BeatL'):
                for hand in m.metadata['hands'].values():
                    if hand['strike']:assert hand['sample']==22 and abs(hand['height_cm'])<.125
                    else:assert hand['height_cm']>8
        assert all(w['bad']==0 and w['skew']==0 for w in rows)
        pack(r,bank,'Acclaim')
        allrows.extend(rows)
    write(allrows,'ArouseJoints')
    assert max(m1.metadata['prop_cm'].values())<.78
    # Each point lives in the holding performer's component. The game
    # first advances their common clock and then samples the live skeleton.
    path=Path(__file__).parents[1]/'Content/River/Data/Sun.json'
    score=dict(hz=60,seconds=m1.t,stride=front.shape[1]+rear.shape[1]+lead.shape[1],
        stow=player[-1].metadata['tips'],frames=np.c_[front,rear,lead].round(5).tolist())
    print(score['seconds'],score['stride'])
    path.write_text(json.dumps(score,separators=(',',':'))+'\n')
if __name__=='__main__':save_score()
