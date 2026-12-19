"""Reconstruct the final skinned hand and compare with the stone and tray.
This uses a second set of traces from UE, not the offline wrist targets.
"""
import csv,sys,json,igl
from kin_review import view
from kin_clasp import PAIRS
from stride_replay import UE,replay,ROOT,mag,np,R

def shells(p):
    r=np.linalg.norm(p[...,:2],axis=-1)
    z=p[...,2]
    # Turned foot and braided trim. The caliper follows the same centrelines
    # as bian_breeze.cradle(). Negative values inside the wood.
    gap=mag(p)-2.63
    for h,rad,w in [(.45,2.612,.082),(.873,2.5,.099),(1.555,2.38,.17),
                    (2.334,4.,.106),(2.566,4.54,.106),(2.978,4.58,.14)]:
        gap=np.minimum(gap,np.hypot(z-h,r-rad)-w)
    foot=np.array([[1.02,2.39],[1.385,2.267],[1.85,2.415],[2.31,3.966],
                   [2.51,4.515],[2.801,4.61],[3.,4.57],[3.072,3.94]])
    radius=np.interp(z,foot[:,0],foot[:,1])
    inside=np.maximum(np.maximum(1.02-z,z-3.072),r-radius)
    return np.minimum(gap,inside)

def measure(case):
    folder=ROOT/'Saved/Checks'/case
    j=ord(case[4])-65
    table=np.genfromtxt(folder/'Partners.csv',names=True,delimiter=',',encoding='utf-8-sig')
    adult=223+2*j;child=adult+1
    checks=[view(case,k) for k in (adult,child)]
    r,m=replay(case,child,PAIRS[j][1],version='Clasp')
    # Include the cuff for the collision check. Clasp only alters the left hand.
    edges=(r.v[:,0]-r.P['hand_r'][0])<.073
    ids,indices=np.unique(r.tri[edges[r.tri].all(axis=1)],return_inverse=True)
    f=np.ascontiguousarray(indices.reshape(-1,3),dtype=np.int64)
    wrist=r.skin(m,ids)@UE*100.
    valid=(table['visible']>0)&(table['size']>.9975)&(table['grip']>.998)
    a=table[valid]
    idx=np.searchsorted(m.frame,a['frame'])
    assert len(a)>4 and np.array_equal(m.frame[idx],a['frame'])
    center=np.array([a[k] for k in 'xyz']).T
    rotation=R.from_quat(np.array([a['q'+k] for k in 'xyzw']).T).as_matrix()
    q=(wrist[idx]-center[:,None])@rotation
    # Nearest triangle to the actual sphere. Also test material near the
    # rings and lip, including centroids and edge midpoints every 7th frame.
    gap=[];inside=[];samples=0
    for n,v in enumerate(q):
        d2,_,_=igl.point_mesh_squared_distance(np.zeros((1,3)),np.ascontiguousarray(v),f)
        gap.append(float(np.sqrt(d2[0]))-2.63)
        if not n%7:
            faces=v[f]
            v=np.vstack([v,faces.mean(axis=1),(.5*(faces+np.roll(faces,-1,axis=1))).reshape(-1,3)])
        inside.append(float(shells(v).min()))
        samples+=len(v)
    def stats(z):return np.round(np.percentile(z,[0,50,100]),6).tolist()
    report=json.loads((folder/'report.json').read_text(encoding='utf-8-sig'))
    out=dict(route=case,passage=report['pass'],bodies=checks,vertices=samples,frames=len(idx),sphere_mm=stats(np.array(gap)*10),
             rim_mm=stats(np.array(inside)*10),tilt=stats(a['tilt']),drift_cm=stats(a['drift']),
             speed_dps=max(b['worst'][0]['speed'] for b in checks),
             reversed_bends=sum(b['bad'] for b in checks),side_bends=sum(b['lateral'] for b in checks))
    (folder/'Palm.json').write_text(json.dumps(out,indent=2))
    print({k:v for k,v in out.items() if k!='bodies'},flush=True)
    return out

if __name__=='__main__':
    works=[measure(k) for k in sys.argv[1:]]
    if not works or any(r['reversed_bends'] or r['side_bends'] or r['rim_mm'][0]<-.12 or r['sphere_mm'][-1]>1.34 for r in works):
        raise SystemExit('Check wrist travel and contact')
