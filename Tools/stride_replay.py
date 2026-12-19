"""Replay final UE bone transforms on the original skin. Millimetres of
translation precision are useful to distinguish timing from compression.
"""
from stride_audit import *
UE=np.array([[0.,-1.,0.],[0.,0.,1.],[1.,0.,0.]])
BASE=np.eye(3)[[0,2,1]]
def replay(case,i=0,name='FerryRunner',scale=(1,1,1),version=None,samples=None):
    rows=samples
    if rows is None:
        data=ROOT/'Saved/Checks'/case/'Skeleton.csv'
        with data.open(encoding='utf-8-sig') as f:
            rows=[d for d in csv.DictReader(f) if int(d['id'])==i]
    if not rows:raise ValueError((case,i,'no skeleton'))
    def col(k):
        return np.array([float(d[k]) for d in rows])
    labels=np.array([d['clip'] for d in rows])
    if not i and name=='FerryRunner' and version is None and rows[0].get('outfit')=='SK_Heron':
        name='NightHeron'
    r=Rig(name, version or ('Flow' if col('flow')[0] else None))
    P={};Q={};e=[]
    d=Note(clip=case,n=len(rows),P=P,Q=Q,labels=labels)
    for k in list(rows[0]):
        if '.' not in k and k not in ('clip','outfit'):setattr(d,k,col(k))
    d.t=d.time[-1]-d.time[0]
    ks={k.lower():k for k in rows[0]}
    for k in r.names:
        P[k]=np.column_stack([col(ks[(k+'.'+c).lower()]) for c in 'xyz'])@UE.T*.01
        quat=np.column_stack([col(ks[(k+'.'+c).lower()]) for c in 'ijkw'])
        Q[k]=UE@R.from_quat(quat).as_matrix()@BASE
        if r.par[k] and k!='pelvis':
            e.append(mag(P[k]-P[r.par[k]]-Q[r.par[k]]@r.delta[k]))
    d.residual=np.stack(e,axis=-1)
    return r,d
def stance(r,m,ground=None):
    if ground is None:ground=np.where(m.grounded,m.floor,np.median(m.floor[m.grounded>.5]))*.01
    if not callable(ground) and not np.isfinite(ground).all():raise ValueError('no ground data')
    for s in SIDES:
        # Obtain the same vertex's two samples at the midpoint of a contact.
        xyz=r.skin(m,r.sock[s])
        if callable(ground):
            xyz[:,:,1]-=ground(xyz)
        else:xyz[:,:,1]-=np.broadcast_to(ground,m.n)[:,None]
        low=xyz[:,:,1].min(1)
        start=xyz[:-1];end=xyz[1:]
        idx=np.arange(len(start))
        mid=(start+end)*.5
        heel=mid[:,:,1].argmin(1)
        val=mid[idx,heel,1]
        slip=(end-start)[idx,heel]
        horizontal=mag(slip[:,[0,2]])
        yield Note(side=s,lo=low,down=val<.015,dx=horizontal,drift=slip,heel=heel,mid=val)
def portions(r,m,segments=None):
    if segments is None:
        segments={'Walk':(1.424,3.634),'Jog':(4.089,6.187),'Run':(6.76,9.32),
                  'Start':(.93,1.424),'Faster':(3.634,4.089),'Burst':(6.187,6.76),
                  'Brake':(9.32,10.1),'Turn':(10.1,12.86),'Leap':(13.7,15.8)}
    contacts=list(stance(r,m))
    for label,(a,b) in segments.items():
        ok=(m.time[:-1]>=a)&(m.time[1:]<=b)
        if not np.any(ok):continue
        x=np.where(ok)[0]
        mean=float(np.mean(m.speed[x]))
        land=(m.contact[1:]>0.)&ok
        low=np.minimum(*[c.lo[x] for c in contacts])
        use=np.stack([c.down&ok for c in contacts])
        stridecount=int(np.sum(use[:,1:]&~use[:,:-1]))
        cycles=np.sum(np.diff(m.step)%1.*ok)*2
        if cycles<1:cycles=stridecount
        drift=np.stack([c.dx for c in contacts])
        slip=100*drift[use].sum()/max(1,cycles)
        diff=np.r_[np.nan,np.diff(m.time)][1:]
        distances=np.stack([c.dx/diff for c in contacts])
        steps=100*np.minimum(*[c.lo[1:][land] for c in contacts])
        yield dict(label=label,samples=len(x),mean_cm_s=mean,slip_cm=slip,contacts=stridecount,
            drift_mean_cm_s=100*distances[use].mean() if use.any() else None,
            flight_pct=100*np.mean(low>.015),min_cm=100*low.min(),low_median_cm=100*np.median(low),
            cue_count=len(steps),cue_cm=np.round(steps,2).tolist(),
            bone_keys=sorted({(k,int(m.keys[j])) for j,k in zip(x,m.labels[x])}))
def report(case):
    r,m=replay(case)
    results=check(r,m)
    errors=100*np.max(m.residual)
    print('case',case,m.n,'worst fk cm %.4f'%errors)
    for q in results:
        print(q['side'],q['limb'],'%.1f..%.1f  bad %d  plane %.1f  tip %.1f'%(q['low'],q['high'],q['bad'],q['offaxis'],q['tip']))
    poses=[]
    for k in r.names:
        parent=r.par[k];x=inv(m.Q[parent])@m.Q[k] if parent else m.Q[k]
        delta=np.rad2deg(mag(rv(inv(x[:-1])@x[1:])))
        j=int(np.argmax(delta))
        poses.append([k,round(float(delta[j]),4),round(m.time[j],4),m.labels[j],m.labels[j+1]])
    poses.sort(key=lambda q:-q[1])
    print('most rapid',poses[:4])
    angles=[];raw=[]
    for d in portions(r,m):
        raw.append(d)
        print('%s %.0f cm/s %.2fcm/step air %.1f%% min %.2fcm cues'%(d['label'],d['mean_cm_s'],d['slip_cm'],d['flight_pct'],d['min_cm']),d['cue_cm'],d['bone_keys'])
    data=dict(case=case,frame_count=m.n,worst_fk_cm=errors,joints=results,max_angles=poses,spans=raw)
    (CACHE/(case+'.json')).write_text(json.dumps(data,indent=2,default=float))
if __name__=='__main__':
    for a in sys.argv[1:]:report(a)
