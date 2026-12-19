"""Use final posed hands to fit a small common wrist correction in cm.

The neutral walk cannot show every wrinkle at the moving cuff. Select the
extreme deformations and solve a linearized, symmetric contact constraint.
Both hands keep the same shared target in space. The subsequent UE replay
is independent and includes the elbow response, unlike this estimate.
"""
from kin_skin import *
from scipy.optimize import minimize
import argparse,copy

def surfaces(case,profile):
    folder=ROOT/'Saved/Checks'/case
    with (folder/'Partners.csv').open(encoding='utf-8-sig') as f:rows=list(csv.DictReader(f))
    def col(k):return np.array([float(r[k]) for r in rows])
    fr=col('frame')
    held=col('held')
    j='ABCD'.index(case[5])
    group=PAIRS[j][:2]
    ready=np.flatnonzero(held>.99999)
    assert len(ready)>10
    mats=[turn(2,np.deg2rad(col('yaw'+str(q))[ready])) for q in (0,1)]
    hands=[]
    for i,(k,s) in enumerate(zip(group,'rl')):
        p=replay_pads(case,223+2*j+i,k,profile[k],s,fr,held)
        if i==0:anchor=p.pt[ready]
        v=(p.v[ready]-anchor[:,None])@mats[0]
        hands.append(Note(v=v,f=p.f))
    with (folder/'Surface.csv').open(encoding='utf8') as f:
        before=list(csv.DictReader(f))
    worst=min([r for r in before if float(r['weight'])>.99999],key=lambda r:float(r['mm']))
    start=np.where(ready==int(worst['index']))[0][0]
    ids=[start]
    dist=np.inf
    for _ in range(14):
        p=ids[-1]
        dist=np.minimum(dist,sum(np.square(h.v-h.v[p]).sum((1,2)) for h in hands))
        nxt=int(np.argmax(dist))
        if dist[nxt]<.0002:break
        ids.append(nxt)
    print(case,len(ready),len(ids),flush=True)
    return [tuple(Note(v=h.v[k],f=h.f) for h in hands) for k in ids]

def fit(shapes,margin):
    # A positive offset moves the adult hand to +x and the child hand
    # the same distance to -x in the unrotated pose.
    def closest(x):
        result=[]
        for a,b in shapes:
            for lead,moving,fixed in [(1,a,b),(-1,b,a)]:
                p=points(moving,2)+x*lead
                s=Surface(fixed)
                d,n,_=s.query(p,True)
                idx=d<.26
                result.append((d[idx],n[idx]*lead))
        return np.hstack([d for d,n in result]),np.vstack([n for d,n in result])
    x=np.zeros(3)
    for k in range(5):
        d,n=closest(x)
        print(k,round(float(d.min()*10),3),'mm',np.round(x,4),len(d),flush=True)
        if d.min()>margin-.0002:break
        # Keep the correction small even where contact is curved.
        base=d-n@x-margin
        def score(y):
            e=np.minimum(base+n@y,0.)
            return e@e+.0013*(y@y),2.*(n.T@e+.0013*y)
        opt=minimize(score,x,jac=True,method='BFGS',options=dict(gtol=1.e-10))
        x=opt.x
        if mag(x)>.32:raise ArithmeticError('Over three millimetres of adjustment')
    tests=[]
    for a,b in shapes:
        t=marks(Note(v=a.v+x,f=a.f),b,2)
        tests.append([t['signed_mm'],*t['near'],t['span_mm']])
    tests=np.array(tests)
    print('range',tests.min(0).round(3),tests.max(0).round(3),flush=True)
    return x,tests

def refine(suffix,tag,save=False,source='Pads02Fit'):
    controls=json.loads((BASE/(source+'.json')).read_text())
    profile=copy.deepcopy(controls)
    for large,little,space,_ in PAIRS:
        for key,d in [(large,0.),(little,space)]:
            row=profile[key]
            Q=R.from_quat(row['orientation']).as_matrix()
            row['offset']=(Q.T@(np.array(row['spot'])+[d,0.,0.]-row['wrist'])).tolist()
    result={}
    eligible=True
    for c,(large,little,space,_) in zip('ABCD',PAIRS):
        x,m=fit(surfaces('house'+c+suffix,profile),.021)
        eligible=eligible and min(m[:,0])>0.02 and max(m[:,0])<1.1 and min(m[:,1:3].ravel())>=2
        result[large]=dict(delta=x.tolist(),check=m.tolist())
        for key,d in [(large,.5),(little,-.5)]:
            row=controls[key]
            row['wrist']=(np.array(row['wrist'])+d*x).tolist()
    (BASE/(tag+'.json')).write_text(json.dumps(result,indent=2))
    (BASE/(tag+'Fit.json')).write_text(json.dumps(controls,indent=2))
    if save:
        if not eligible:raise ValueError('Hold clearance or reach')
        (BASE/'Fingers.json').write_text(json.dumps(controls,indent=1))
        publish()

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('suffix')
    p.add_argument('tag')
    p.add_argument('--save',action='store_true')
    args=p.parse_args()
    refine(args.suffix,args.tag,args.save)
