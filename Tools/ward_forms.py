"""Gate spearmanship on the market gait. Sign in the left wrist determines the front grip."""
from stride_fit import *
from stride_export import pack
from stride_audit import check
from stride_handle import mallet
from scipy.optimize import least_squares
from math import tau

class Arm:
    def __init__(self,r,m,s):
        self.s=s
        self.sg=SIGN[s]
        self.p=m.P['upperarm_'+s][0]
        self.a=r.delta['lowerarm_'+s];self.b=r.delta['hand_'+s]
        self.U=axes(self.a,Z);self.V=axes(self.b,Z)
        self.base=m.Q['upperarm_'+s][0]
        self.offset=mallet(s)
        self.Qrest=m.Q
    def fk(self,x):
        u=self.base@rot(x[...,:3])
        v=u@self.U@turn(2,x[...,3])@turn(0,x[...,4])@self.V.T
        w=v@self.V@turn(1,x[...,5])@turn(2,x[...,6])@self.V.T
        e=self.p+u@self.a;hand=e+v@self.b
        return u,v,w,e,hand+w@self.offset
    def fit(self,want,direction,start=None):
        sg=self.sg
        start=np.array([0.,0.,0.,1.42,0.,0.,0.]) if start is None else start
        def costs(x):
            u,v,w,e,g=self.fk(x)
            return np.r_[(g-want)*27.,(w@Z-direction)*4.8, (e-np.array([.31*sg,1.17,-.064]))*.87,
                         np.minimum(.0,sg*e[0]-.205)*10., x[:3]*.012,x[4]*.021,x[5:]*.18,
                         np.maximum(.0,mag(x[5:])-.756)*2.,(x-start)*.018]
        box=np.array([3.72,3.72,3.72,2.39,1.874,.76,.61])
        out=least_squares(costs,start,bounds=(np.r_[-box[:3],.111,-box[4:]],box),max_nfev=77,ftol=1.e-6)
        return out.x
def load():
    r=Rig('GateClerk','Flow')
    m=r.read('Rest')
    return r,m,Arm(r,m,'r'),Arm(r,m,'l')
def put_arm(m,s,v):
    for k,q in zip(['upperarm','lowerarm','hand'],v):
        m.Q[k+'_'+s]=np.broadcast_to(q,(m.n,3,3)).copy()
def build():
    r,m,A,B=load()
    start=[-.295,1.092,.158]
    upright=[.046,.996,.08]
    initial=A.fit(start,unit(np.array(upright)))
    held=A.fk(initial)
    patrol=r.read('Walk')
    for a,name,k in [(m,'Sentry',.006),(patrol,'Patrol',.036)]:
        a.clip=name
        # Let the rear arm absorb the shoulder's gait and breathing.
        sway=k*np.sin(a.time/a.t*tau)
        put_arm(a,'r',[turn(0,sway)@q for q in held[:3]])
        a.P=r.fk(a.Q,a.P['pelvis'])
    frames=39
    t=np.arange(frames)
    b=Note(n=frames,clip='Brace',t=(frames-1)/60.,time=t/60.,Q={k:np.repeat(v[:1],frames,axis=0)for k,v in m.Q.items()})
    keys=[0,8,17,24,31,38]
    from scipy.interpolate import PchipInterpolator
    road=PchipInterpolator(keys,[start,[-.334,1.12,.177],[-.361,1.127,.153],[-.345,1.104,.096],[-.306,1.083,.066],[-.293,1.074,.091]])(t)
    tilt=unit(PchipInterpolator(keys,[upright,[.171,.958,.171],[.479,.686,.537],[.661,.341,.649],[.736,.052,.671],[.724,.104,.684]])(t))
    prev=initial
    past=None
    near=[]
    far=[]
    # Solve from the same elbow branch every time.
    sample=np.unique(np.r_[t[::2],31,35,37])
    for i in sample:
        prev=A.fit(road[i],tilt[i],prev)
        near.append(prev)
    q=CubicSpline(sample,np.array(near))(t)
    u,v,w,e,g=A.fk(q)
    put_arm(b,'r',[u,v,w])
    dest=g+(w@Z)*.386
    aim=-(w@Z)
    for i in t[20:][::-1]:
        past=B.fit(dest[i],aim[i],past)
        far.append(past)
    q=np.stack(far[::-1])
    left=B.fk(q)
    for k,sol in zip(['upperarm_l','lowerarm_l','hand_l'],left[:3]):
        delta=b.Q[k][0]
        b.Q[k]=mix(delta,np.concatenate([np.repeat(sol[:1],20,axis=0),sol]),smooth(4.,27.,t))
    b.P=r.fk(b.Q,np.repeat(m.P['pelvis'][:1],frames,axis=0))
    checks=[]
    for clip in [m,patrol,b]:
        checks.extend(check(r,clip))
    for row in checks:assert row['bad']==0 and row['skew']==0,row
    peaks,_=pack(r,[m,patrol,b],'OnDuty')
    pad=b.P['hand_l']+b.Q['hand_l']@mallet('l')
    error=np.max(mag(pad[27:]-dest[27:]))*100.
    if error>.44:raise ValueError(error)
    print('peak change',max(p['delta_deg'] for p in peaks),'grip cm',error)
    print('palm at',g[-1],w[-1]@Z)
    (ROOT/'QA/NightHeron/Pole.json').write_text(json.dumps(dict(max_cm=error,readings=checks),indent=2))
if __name__=='__main__':build()
