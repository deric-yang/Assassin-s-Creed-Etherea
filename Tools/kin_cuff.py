"""Fit the grandparent's grip to the rolled cuff, using posed UE samples.

Rigid angular correction about the shared grip point plus symmetric offset of
the two wrists. Small angles and centimetres. This predicts a new calibration.
Re-export UE wrist samples to test the resulting two-bone solution separately.
"""
from kin_pressure import *

def contact(families,x,lever):
    # Work in the local frame of the adult. Roll the larger hand, where
    # small changes can affect both near and far fingers.
    rot=R.from_rotvec(x[3:]/lever).as_matrix()
    for a,b in families:
        yield Note(v=a.v@rot.T+x[:3],f=a.f),b

def estimate(families,lever=10.,margin=.022):
    x=np.zeros(6)
    for it in range(6):
        blocks=[]
        for a,b in contact(families,x,lever):
            for lead,moving,fixed in [(1,a,b),(-1,b,a)]:
                p=points(moving,2)
                d,n,near=Surface(fixed).query(p,True)
                sel=d<.28
                at=(p if lead>0 else near)[sel]-x[:3]
                force=n[sel]*lead
                blocks.append(np.column_stack((d[sel],force,np.cross(at,force)/lever)))
        m=np.vstack(blocks)
        d=m[:,0];n=m[:,1:]
        base=d-n@x-margin
        def cost(y):
            e=np.minimum(base+n@y,0.)
            return e@e+.001*(y@y),2.*(n.T@e+.001*y)
        opt=minimize(cost,x,jac=True,method='BFGS',options=dict(gtol=1.e-10))
        if mag(opt.x-x)<.0001:break
        x=opt.x
    out=[]
    for a,b in contact(families,x,lever):
        s=marks(a,b,2)
        out.append([s['signed_mm'],*s['near'],s['span_mm']])
    m=np.array(out)
    x[3:]/=lever
    print(lever,x.round(6),round(float(mag(x[:3])*5),3),'mm per wrist',round(float(np.rad2deg(mag(x[3:]))),3),'degrees',m.min(0),m.max(0),flush=True)
    return x,m

def update(cases,lever,tag,save=False):
    source=json.loads((BASE/'Press02Fit.json').read_text())
    if save:assert source==json.loads((BASE/'Fingers.json').read_text())
    # Arm06's Surface.csv is based on the pre-correction sockets.
    prof=copy.deepcopy(source)
    big,small,space,_=PAIRS[1]
    for key,d in ((big,0.),(small,space)):
        u=prof[key]
        Q=R.from_quat(u['orientation']).as_matrix()
        u['offset']=(Q.T@(np.array(u['spot'])+[d,0.,0.]-u['wrist'])).tolist()
    batches=[]
    for case in cases:
        assert case.startswith('houseB')
        batches.extend(surfaces(case,prof))
    x,m=estimate(batches,lever)
    if mag(x[:3])>.32 or np.rad2deg(mag(x[3:]))>3.5 or m[:,0].min()<.05 or m[:,0].max()>1. or m[:,1:3].min()<2:
        raise ValueError('Check the tissue contact and angle limits')
    A,B=source[big],source[small]
    roll=R.from_rotvec(x[3:])
    shift=x[:3]*.5
    A['wrist']=(roll.apply(np.array(A['wrist'])-A['spot'])+A['spot']+shift).tolist()
    A['orientation']=(roll*R.from_quat(A['orientation'])).as_quat().tolist()
    B['wrist']=(np.array(B['wrist'])-shift).tolist()
    (BASE/(tag+'Fit.json')).write_text(json.dumps(source,indent=2))
    (BASE/(tag+'.json')).write_text(json.dumps(dict(source='Press02Fit',cases=cases,lever=lever,delta=x.tolist(),check=m.tolist()),indent=2))
    if save:
        (BASE/'Fingers.json').write_text(json.dumps(source,indent=1))
        publish()
