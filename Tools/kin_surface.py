"""Fit the actual finger surfaces, not just coincident palm sockets.

Offline only. Uses libigl to find triangles and reject inside points. The
calibration is solved on the mean Walk shoulder position, so moving hands
still need a second, independent check of the animated poses.
"""
import igl
from kin_pads import *

def points(q,extra=1):
    v=q.v
    if not extra:return v
    f=q.f
    v=np.vstack([v,q.v[f].mean(axis=1)])
    if extra>1:
        tri=q.v[f]
        edges=(tri+np.roll(tri,-1,axis=1))*.5
        v=np.vstack([v,edges.reshape(-1,3)])
    return np.unique(np.round(v,6),axis=0)

class Surface:
    def __init__(self,q):
        self.v=q.v.copy()
        self.f=q.f[:,::-1].astype(np.int64)
        self.f=np.ascontiguousarray(self.f)
        tri=self.v[self.f]
        v=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
        assert np.einsum('ij,ij->',tri[:,0]-q.v.mean(0),v)>0
        self.n=unit(v)
        self.tree=igl.AABB()
        self.tree.init(self.v,self.f)
    def query(self,p,verify=False):
        sq,ix,near=self.tree.squared_distance(self.v,self.f,p)
        if verify:
            # A cuff is open on the upper arm side. Only accept winding
            # numbers past a half turn. Use actual triangle distances.
            inside=igl.fast_winding_number(self.v,self.f,p)>.5
        else:
            inside=np.einsum('ij,ij->i',p-near,self.n[ix])<0.
        d=np.sqrt(np.maximum(sq,1.e-14))*np.where(inside,-1.,1.)
        return d,(p-near)/d[:,None],near
def marks(a,b,extra=2):
    gap=1.e6;worst=0.;close=[];negative=0;count=0;offsets=[]
    for q,t in ((a,b),(b,a)):
        p=points(q,extra)
        d,_,near=Surface(t).query(p,True)
        gap=min(gap,d.min());negative+=int((d<-.05).sum());count+=len(d)
        close.append(int((abs(d)<.16).sum()))
        offsets.append((near+p)[abs(d)<.16]*.5)
    v=np.vstack(offsets)
    spot=v.mean(0) if len(v) else np.zeros(3)
    return dict(signed_mm=round(10.*gap,3),inside=negative,count=count,near=close,span_mm=round(10.*mag(np.ptp(v,axis=0)),2) if len(v) else 0.,
                centre=spot.round(5).tolist())

def initial(d,P,spacing):
    record=P[d.name]
    ori=R.from_quat(record['orientation']).as_matrix()
    wrist=np.array(record['wrist'])-[spacing,0.,0.]
    d.P=d.P-[spacing,0.,0.]
    pole=np.array(record['pole'])
    loc=solveik(d,wrist,ori,pole)
    m=cutaway(d,ori,wrist,loc.loc[0])
    return Note(d=d,M=ori,wrist=wrist,normal=ori@d.normal,pole=pole,old=loc,mesh=m,surface=Surface(m),q=spacing)

def solve(A,B,extra=0,start=None,slack=.038):
    # Parameters in world cm and radians. Keep the probe meshes rigid
    # inside each iteration, then check on the actual bent wrists again.
    def maps(x):
        y=x.reshape(2,6)
        q=rot(y[:,3:])
        a,b=A.wrist,B.wrist
        t=np.array([a,b])+y[:,:3]
        return q[0],t[0],q[1],t[1]
    def relative(x):
        a,u,b,v=maps(x)
        return ((a.T@b,A.wrist+a.T@(v-u)),(b.T@a,B.wrist+b.T@(u-v)))
    def joints(x):
        e=[x.reshape(2,6).flatten()*np.tile([.37]*3+[3.38]*3,2)]
        a,u,b,v=maps(x)
        for d,T,w in ((A,a,u),(B,b,v)):
            s=solveik(d.d,w,T@d.M,d.pole)
            e.extend([np.maximum(s.margin+.14,0.)*6.,
                      np.maximum(np.abs(s.theta)-1.48,0.)*5.,
                      np.maximum(s.bend-.53,0.)*10.,s.bend*.085])
        return np.concatenate(e)
    # Probe only the surfaces within reach. Hard pressure below the
    # threshold plus a small attraction over the two facing pads.
    samples=[]
    for moving,fixed in ((B,A),(A,B)):
        p=points(moving.mesh,extra)
        d,_,_=fixed.surface.query(p,True)
        samples.append((p[d<2.95]-moving.wrist,fixed.surface,d[d<2.95]))
    differential=2.e-5
    axes=np.eye(12)*differential
    def evaluate(x):
        paths=relative(x)
        R=[joints(x)]
        J=[np.stack([joints(x+v)-R[0] for v in axes],axis=1)/differential]
        deformed=[relative(x+v) for v in axes]
        for j,((p,s,init),(q,t)) in enumerate(zip(samples,paths)):
            y=p@q.T+t
            d,g,_=s.query(y,True)
            derivatives=np.stack([np.einsum('ij,ij->i',p@a[j][0].T+a[j][1]-y,g) for a in deformed],axis=1)/differential
            # Avoid over-counting dense fingertip regions.
            factor=np.clip(17.*np.sqrt(130./len(y)),4.,21.)
            snap=np.exp(-.5*(init/.61)**2)*.097
            R.extend([np.minimum(d-slack,0.)*factor,(d-.065)*snap])
            J.extend([derivatives*((d<slack)*factor)[:,None],derivatives*snap[:,None]])
        return np.concatenate(R),np.vstack(J)
    cache=[None,None]
    def value(x):
        if not np.array_equal(x,cache[0]):cache[:]=x.copy(),evaluate(x)
        return cache[1]
    res=least_squares(lambda x:value(x)[0],np.zeros(12) if start is None else start,
          jac=lambda x:value(x)[1],max_nfev=47,ftol=2.e-5,gtol=2.e-5)
    return res.x,res.cost,maps(res.x)

def run(tag,steps=2,save=False):
    profiles=json.loads((BASE/'Fingers.json').read_text())
    samples=[];checks={}
    for large,little,space,h in PAIRS:
        A=initial(read(large,True),profiles,0.)
        B=initial(read(little,False),profiles,space)
        before=marks(A.mesh,B.mesh)
        print(large,little,'start',before,flush=True)
        new=None
        for i in range(steps):
            # A crossed starting position can be trapped in a separate
            # finger. Approach from the open side and keep the better fit.
            x,cost,form=solve(A,B,min(i,2),slack=[.098,.064,.041][min(i,2)])
            if i==0 and cost>6:
                for amount in [1.63,3.72]:
                    shift=A.normal*amount
                    trial=solve(A,B,0,np.r_[shift,np.zeros(3),-shift,np.zeros(3)],.098)
                    if trial[1]<cost:x,cost,form=trial
            a,u,b,v=form
            rom=[]
            for d,T,w,shift in [(A,a,u,0.),(B,b,v,space)]:
                Q=T@d.M
                arm=solveik(d.d,w,Q,d.pole)
                d.mesh=cutaway(d.d,Q,w,arm.loc[0])
                d.surface=Surface(d.mesh)
                d.wrist=w;d.M=Q
                rom.append([round(float(np.degrees(np.max(abs(m)))),2) for m in [arm.theta,arm.bend]]+[round(float(arm.slip.max()),4)])
                row=profiles[d.d.name]
                row['wrist']=(w+[shift,0.,0.]).tolist()
                row['orientation']=R.from_matrix(Q).as_quat().tolist()
            new=marks(A.mesh,B.mesh)
            print(' revise',i,round(cost,2),rom,new,flush=True)
        if not new['span_mm']:raise ValueError(large+' lost hold')
        for d in (A,B):profiles[d.d.name]['spot']=new['centre']
        samples.append((A.mesh,B.mesh))
        checks[large]=dict(old=before,new=new,rom=rom)
    show(samples,tag)
    (BASE/(tag+'.json')).write_text(json.dumps(checks,indent=2))
    (BASE/(tag+'Fit.json')).write_text(json.dumps(profiles,indent=2))
    if save:
        for name,control in checks.items():
            if abs(control['new']['signed_mm'])>.77 or control['new']['inside'] or min(control['new']['near'])<3 or any(roll>96 or bend>33 or err>.01 for roll,bend,err in control['rom']):
                raise ValueError((name,control))
        (BASE/'Fingers.json').write_text(json.dumps(profiles,indent=1))
        publish()
if __name__=='__main__':
    run(sys.argv[1] if len(sys.argv)>1 else 'Pads',int(sys.argv[2]) if len(sys.argv)>2 else 3,'--save' in sys.argv)
