"""Apply a small, shared rest adjustment from the closest recorded pairs.
Fingers are posed by the existing morph. Refine socket translations and
rotation, with contact pressure computed bidirectionally on the skin.
"""
from kin_cuff import *
def rest(samples,lever=6.2,margin=.023,period=.053):
    x=np.zeros(6)
    last=None
    for it in range(10):
        blocks=[];springs=[]
        for a,b in contact(samples,x,lever):
            skin=[]
            for lead,moving,fixed in ((1,a,b),(-1,b,a)):
                p=points(moving,2)
                d,n,near=Surface(fixed).query(p,True)
                # Include a cuff even when the starting shape has penetrated
                # by more than one finger pad. Keep a few closest samples
                # during the first iterations of the signed solve.
                selected=d<max(.365, min(1.25, np.partition(d,4)[4]+.005))
                at=(p if lead>0 else near)[selected]-x[:3]
                force=n[selected]*lead
                group=np.column_stack([d[selected],force,np.cross(at,force)/lever])
                if not len(group):continue
                skin.extend(group)
                blocks.append(group)
                low=group[:,0].argsort()[:3]
                springs.extend(group[low])
            if not skin:raise ValueError('Grip lost in the recorded pose')
        s=np.array(springs)
        m=np.vstack(blocks)
        d=m[:,0];n=m[:,1:];base=d-n@x-margin
        b=s[:,1:];g=s[:,0]-b@x-period
        def cost(y):
            f=np.minimum(base+n@y,0.)
            e=np.maximum(g+b@y,0.)
            w=.0017
            return f@f+.005*(y@y)+w*(e@e),2.*(n.T@f+.005*y+w*(b.T@e))
        opt=minimize(cost,x,jac=True,method='BFGS',options=dict(gtol=1.e-9))
        merit=max(0.,.014-d.min())+max(.0,s[:,0].max()-.12)*.044+mag(x)*.002+np.maximum(d.min()-.041,0.)*.029
        if last is None or merit<last[0]:last=merit,x
        if mag(opt.x-x)<.0002:break
        x=opt.x*.84+.16*x
    x=last[1].copy()
    out=[]
    for a,b in contact(samples,x,lever):
        s=marks(a,b,2)
        out.append([s['signed_mm'],*s['near'],s['span_mm']])
    m=np.array(out);x[3:]/=lever
    print(lever,x.round(5),round(float(mag(x[:3])*5),3),'mm',round(float(np.rad2deg(mag(x[3:]))),3),'degrees',m.min(0),m.max(0),flush=True)
    return x,m

def refine(tag,base='Shoulder01',tests=('','NearTalk'),letters='ABD',levers=None):
    p=json.loads((BASE/(base+'Fit.json')).read_text())
    prof=copy.deepcopy(p)
    for large,small,space,_ in PAIRS:
        for key,d in ((large,0.),(small,space)):
            u=prof[key];Q=R.from_quat(u['orientation']).as_matrix()
            u['offset']=(Q.T@(np.array(u['spot'])+[d,0.,0.]-u['wrist'])).tolist()
    summary={}
    for label in letters:
        large,small,space,h=PAIRS['ABCD'.index(label)]
        batch=[]
        for phase in tests:batch.extend(surfaces('house'+label+phase+base,prof))
        x,m=rest(batch,lever=levers.get(label,6.2) if levers else 6.2)
        a,b=p[large],p[small]
        turn=R.from_rotvec(x[3:]);t=x[:3]*.5
        a['wrist']=(turn.apply(np.array(a['wrist'])-a['spot'])+a['spot']+t).tolist()
        a['orientation']=(turn*R.from_quat(a['orientation'])).as_quat().tolist()
        b['wrist']=(np.array(b['wrist'])-t).tolist()
        summary[label]=dict(from_case=base,tests=tests,x=x.tolist(),checks=m.tolist())
    (BASE/(tag+'Fit.json')).write_text(json.dumps(p,indent=2))
    (BASE/(tag+'.json')).write_text(json.dumps(summary,indent=2))

def step_toward(tag,previous,stage,limit=.39):
    # Re-sample after a large correction. This intermediate fit is not
    # certified. It exists to seed the next, smaller contact prediction.
    from kin_turn import sockets
    from scipy.spatial.transform import Slerp
    p=json.loads((BASE/(tag+'Fit.json')).read_text())
    prev=json.loads((BASE/(previous+'Fit.json')).read_text())
    summary=json.loads((BASE/(tag+'.json')).read_text())
    for key,row in summary.items():
        x=np.array(row['x'])
        if mag(x[:3])<limit and np.degrees(mag(x[3:]))<3.85:continue
        lam=min(limit/mag(x[:3]),np.deg2rad(3.85)/max(mag(x[3:]),1.e-8))
        assert .2<lam<1.
        for n in PAIRS['ABCD'.index(key)][:2]:
            cur=p[n];org=prev[n]
            cur['wrist']=lerp(np.array(org['wrist']),np.array(cur['wrist']),lam).tolist()
            cur['orientation']=Slerp([0.,1.],R.from_quat([org['orientation'],cur['orientation']]))(lam).as_quat().tolist()
    (BASE/(stage+'Fit.json')).write_text(json.dumps(p,indent=2))
    sockets(p)

def place(tag):
    from kin_turn import sockets
    s=json.loads((BASE/(tag+'.json')).read_text())
    p=json.loads((BASE/(tag+'Fit.json')).read_text())
    assert len(p)==8
    for key,row in s.items():
        x=np.array(row['x']);checks=np.array(row['checks'])
        assert np.min(checks[:,0])>.025 and np.max(checks[:,0])<.93 and np.min(checks[:,1:3])>=2,key
        assert mag(x[:3])<.405 and np.degrees(mag(x[3:]))<3.95,key
    sockets(p)
