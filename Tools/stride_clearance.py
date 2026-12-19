"""Left vs right boot/leg triangle overlaps in the final game animation.
Independently skin all measured points. Broad phase uses opposing face
bounds, CGAL tests only the surviving sets. Test the body through the
knee separately from loose hem panels, which have their own weights.
"""
from stride_tack import *
from igl.copyleft import cgal

def limbs(m,r):
    for s in SIDES:
        bones=[v+'_'+s for v in ['ball','foot','calf','thigh']]
        use=(r.weight(bones)>.92)&(r.v[:,1]<.54)
        change=np.cumsum(use)-1
        faces=np.asarray(change[r.tri[use[r.tri].all(axis=1)]],dtype=np.int64)
        indices=np.nonzero(use)[0]
        model=table(m,r,s,indices)
        yield np.ascontiguousarray(model),faces,r.v[indices]*100

def cross(n,debug=False,tailor=None,suffix="",folder=None):
    samples=None
    if folder is not None:
        with (folder/'Skeleton.csv').open(encoding='utf-8-sig') as f:
            samples=[d for d in csv.DictReader(f) if int(d['id'])==0]
    r,m=replay(n,samples=samples)
    if tailor:tailor(r)
    (a,l,al),(b,d,bd)=limbs(m,r)
    nl=a.min(1);ml=a.max(1)
    nr=b.min(1);mr=b.max(1)
    valid=np.all(np.minimum(ml,mr)>=np.maximum(nl,nr),axis=1)
    frame=np.flatnonzero(valid)
    hits=[]
    for i in frame:
        def query(p,f,lo,hi):
            v=p[f]
            return f[np.all((v.max(axis=1)>=lo)&(v.min(axis=1)<=hi),axis=1)]
        left=query(a[i],l,nr[i],mr[i])
        if not len(left):continue
        right=query(b[i],d,nl[i],ml[i])
        if not len(right):continue
        pairs=cgal.intersect_other(a[i],left,b[i],right,detect_only=True)[0]
        if len(pairs):
            p,q=left[pairs[:,0]],right[pairs[:,1]]
            p0,p1=al[p,1],bd[q,1]
            hits.append((int(i),m.time[i],m.step[i],int(m.speed[i]),int(m.yaw[i]),len(pairs),p0.min(),p0.max(),p1.min(),p1.max()))
    profile=OUT/(n+suffix+'Overlap.csv')
    with profile.open('w',newline='') as f:
        c=csv.writer(f);c.writerow(['frame','time','phase','speed','yaw','facepairs','yMinL','yMaxL','yMinR','yMaxR']);c.writerows(hits)
    worst=max([h[5] for h in hits],default=0)
    print(n,m.n,len(hits),'intersecting frames, worst',worst,'foot',sum(min(h[6],h[8])<16. for h in hits),flush=True)
    if debug:
        flag=np.zeros(m.n,bool)
        for h in hits:flag[h[0]]=1
        for i,j in spans(flag):
            h=max([h for h in hits if i<=h[0]<j],key=lambda h:h[5])
            print('%.3f..%.3f  phase%.2f  v%d yaw%d  n%d  left %.1f..%.1f right %.1f..%.1f'%(m.time[i],m.time[j-1],*h[2:]))
    return hits

if __name__=='__main__':
    import argparse
    ap=argparse.ArgumentParser()
    ap.add_argument('cases',nargs='+')
    ap.add_argument('--detail',action='store_true')
    ap.add_argument('--installed')
    args=ap.parse_args()
    for n in args.cases:
        folder=ROOT/'QA'/'Standalone'/args.installed/'Saved'/'Checks'/n if args.installed else None
        cross(n,args.detail,folder=folder)
