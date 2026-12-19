"""Fit arm motion through a physical release point on a diagonal back mount.
Seven independent degrees of freedom. A one-direction elbow hinge, bounded
twist and wrist tilt. Keep a record of the resulting controls in QA.
"""
from stride_fit import *
from scipy.optimize import least_squares
from scipy.sparse import kron,diags,csr_matrix
def attain(r,m,before,after,grip,goal,blade):
    n=len(goal);f=np.arange(n)
    b=m.P['upperarm_r']
    a=r.delta['lowerarm_r'];d=r.delta['hand_r']
    U=axes(a,Z);V=axes(d,Z)
    def angles(q):
        x=inv(U)@inv(q['upperarm_r'])@q['lowerarm_r']@V
        y=inv(V)@inv(q['lowerarm_r'])@q['hand_r']@V
        return np.stack([np.arctan2(x[:,1,0],x[:,0,0]),np.arctan2(x[:,2,1],x[:,2,2]),
                         np.arctan2(-y[:,2,0],y[:,0,0]),np.arcsin(np.clip(y[:,1,0],-.9999,.9999))],axis=1)
    old=m.Q
    h=angles(old)
    keys=[0,4,8,12,14,17,20,26,31,35,37]
    guess=RotationSpline(keys,R.from_matrix(old['upperarm_r'][keys]))(f).as_matrix()
    start=angles(before.Q)[0];end=angles(after.Q)[0]
    tail=CubicSpline([0,4,8,12,14,18,21,27,32,37],[start,h[4],[1.5,.26,0.,0.],h[12],h[14],h[18],h[20],[.46,1.,-.04,.53],[.43,.4,.17,.67],end])(f)
    def fk(x):
        U0=guess@rot(x[:,:3])
        F=U0@U@turn(2,x[:,3])@turn(0,x[:,4])@V.T
        W=F@V@turn(1,x[:,5])@turn(2,x[:,6])@V.T
        e=b+U0@a;w=e+F@d
        return U0,F,W,e,w+W@grip
    target=old['upperarm_r'][keys]
    I=np.array([0,37]);anchor=old['upperarm_r'][I]
    l=1./np.maximum(np.linalg.norm(a),.001)
    centre=m.P['spine_03']
    head=m.P['Head']
    ends=(f==13)
    forceTx=.63+.53*smooth(5,12,f)+38.*ends
    forceQ=.17+.62*smooth(8,12,f)+12.*ends
    pre=smooth(7,13,f)
    def residual(x):
        p=x.reshape(n,7)
        u,v,w,e,g=fk(p)
        direction=w@Z
        columns=[(g-goal)*forceTx[:,None],(direction-blade)*forceQ[:,None]*.184]
        # Keep the unarmed wrist at rest while it passes the cheek.
        columns+=[(e-m.P['lowerarm_r'])*(.106+.18*pre[:,None]),
                  np.minimum(0.,e[:,1:2]-.921),
                  np.maximum(0.,e[:,0:1]+.164)*1.2,
                  np.maximum(0.,g[:,0:1]+.143)*1.55,
                  np.maximum(.0,mag(p[:,5:])[:,None]-.823)*.875,
                  np.maximum(.0,abs(p[:,4:5])-1.346)*.24]
        for obstacle,clearance in [(head,.156),(centre,.177),(e,.064),(m.P['pelvis'],.172)]:
            dif=obstacle-g
            par=np.clip((dif*direction).sum(1),.098,.99)
            dist=mag(dif-direction*par[:,None])
            columns.append((np.minimum(dist-clearance,.0)*pre*2.)[:,None])
        for a0,w0 in [(u,.216),(v,.118),(w,.1),(e,.48),(g,.62)]:
            y=a0.reshape(n,-1)
            columns.append((y-np.roll(y,1,axis=0))*w0*.107*(f>0)[:,None])
            columns.append((2.*y-np.roll(y,1,axis=0)-np.roll(y,-1,axis=0))*w0*((f>0)&(f<n-1))[:,None])
        columns.append((p-np.roll(p,1,axis=0))*(f>0)[:,None]*np.array([.002,.002,.002,.038,.049,.043,.043]))
        columns.append((p[:,3:]-tail)*.009)
        columns.append(p[:,:3]*.006)
        anchor=np.zeros((n,7))
        anchor[I,:3]=p[I,:3]
        anchor[I,3:]=p[I,3:]-np.array([start,end])
        columns.append(anchor*12.)
        return np.hstack(columns).ravel()
    init=np.column_stack([np.zeros((n,3)),tail])
    bounds=np.array([[-3.,-3.,-3.,.128,-1.632,-.79,-.96],[3.,3.,3.,2.43,1.632,.79,.96]])
    init=np.clip(init,bounds[0]+.001,bounds[1]-.001)
    cache=ROOT/'QA/NightHeron/Draw.json'
    import hashlib
    digest=hashlib.sha256(Path(__file__).read_bytes()+goal.tobytes()+blade.tobytes()+init.tobytes()).hexdigest()
    params=json.loads(cache.read_text()) if cache.is_file() else {}
    if params.get('sha256')!=digest:
        count=len(residual(init))//n
        structure=kron(diags(np.ones((3,n)),[-1,0,1],shape=(n,n)),np.ones((count,7)),format='csr')
        res=least_squares(residual,init.ravel(),bounds=tuple(np.tile(bounds,(1,n))),jac_sparsity=structure,max_nfev=66,ftol=1.e-6)
        params=dict(sha256=digest,controls=res.x.reshape(n,7).tolist(),cost=res.cost)
        cache.write_text(json.dumps(params,indent=2))
    p=np.array(params['controls'])
    u,v,w,e,g=fk(p);m.Q.update(upperarm_r=u,lowerarm_r=v,hand_r=w)
    m.P=r.fk(m.Q,m.P['pelvis'])
    return m
from scipy.spatial.transform import RotationSpline
