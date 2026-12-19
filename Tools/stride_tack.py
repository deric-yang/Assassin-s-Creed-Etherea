"""Inspect same-sole drift, support timing and signed bends in a turn.
The comparison runs feed the exact same inputs into a real UE movement
component. Nothing here relies on the contact booleans from the solver.
"""
from stride_replay import *
from scipy.spatial import cKDTree
TACK=[2.203,3.498,4.65,6.116,7.511,8.25,9.45,10.213,11.318,12.41,13.318,14.731,16.113]
OUT=CACHE/'Tack'
OUT.mkdir(parents=True,exist_ok=True)

def table(m,r,s,indices):
    # Evaluate all influences, including the few neighbouring cuff vertices.
    j,w=r.j[indices],r.w[indices]
    pts=np.zeros((m.n,len(indices),3))
    for bone in np.unique(j):
        weight=np.sum((j==bone)*w,axis=1)
        ids=np.nonzero(weight>0.)[0]
        if not len(ids):continue
        key=r.names[bone]
        d=r.v[indices[ids]]-r.base[bone,:3,3]
        pts[:,ids]+=(np.einsum('tij,kj->tki',m.Q[key],d,optimize=True)+m.P[key][:,None,:])*weight[ids][None,:,None]
    return pts

def sole(r,m,s):
    ids=np.where(r.sock[s])[0] if r.sock[s].dtype==np.dtype(bool) else r.sock[s]
    frame=np.arange(m.n-1)
    points=table(m,r,s,ids)
    points[:,:,1]-=m.floor[:,None]*.01
    z=points[:,:,1]*100.
    mid=.5*(z[:-1]+z[1:])
    sel=mid.argmin(1)
    level=mid[frame,sel]
    d=points[frame+1,sel]-points[frame,sel]
    slip=mag(d[:,[0,2]])*100.
    down=level<1.5
    return Note(low=z.min(1),down=down,slip=slip,level=level,dx=d)

def spans(flag):
    cut=np.diff(np.r_[0,flag.astype(int),0])
    return zip(np.nonzero(cut==1)[0],np.nonzero(cut==-1)[0])

def speeds(r,m):
    values={}
    for key in r.names:
        parent=r.par[key]
        if key in ('root','pelvis') or not parent:continue
        q=inv(m.Q[parent])@m.Q[key]
        degrees=np.rad2deg(mag(rv(inv(q[:-1])@q[1:])))
        values[key]=degrees/np.maximum(.002,m.dt[1:])
    return values

def screen(case,dump=False,folder=None):
    if folder:
        with (folder/'Skeleton.csv').open(encoding='utf-8-sig') as f:
            data=[d for d in csv.DictReader(f) if int(d['id'])==0]
    else:data=None
    r,m=replay(case,samples=data)
    assert np.allclose(m.grounded[m.time>1.],1.),case
    checks=check(r,m)
    on=[sole(r,m,s) for s in SIDES]
    left,right=on
    low=np.minimum(left.low,right.low)
    gap=mag((m.P['foot_l']-m.P['foot_r'])[:,[0,2]])*100.
    skew=speeds(r,m)
    turning=np.zeros(m.n,bool)
    windows=TACK if 'Tack' in case else [20.375]
    out=[]
    for step,t in enumerate(windows):
        start=(m.time>=t)
        band=start&(m.time<t+.424)
        turning|=band
        k=np.nonzero(band)[0]
        # Same lowest weighted point between frames. Peak drift tests both
        # soles separately and charges inclinations even at contact transfer.
        foot=band[1:]&band[:-1]
        drift=sum(s.slip[foot&s.down].sum() for s in on)
        distances=[(s.slip[a:b].sum(),s,a,b) for s in on for a,b in spans(s.down&foot)]
        worst=max(distances,key=lambda x:x[0],default=(0,None,0,0))
        elapsed=np.diff(m.time)
        free=sum(elapsed[foot&(left.level>1.5)&(right.level>1.5)])
        longest=max([0.]+[sum(elapsed[a:b]) for a,b in spans(foot&(left.level>1.5)&(right.level>1.5))])
        def around(s):return np.unwrap(np.deg2rad(m.yaw[s]))
        angle=abs(np.rad2deg(around(k)[-1]-around(k)[0]))
        j=k[np.argmin(m.speed[k])]
        limb=max(skew,key=lambda k:skew[k][foot].max())
        at=np.nonzero(foot)[0][np.argmax(skew[limb][foot])]
        item=dict(at=t,deg=angle,phase=m.step[k[0]],load=not bool(low[j]>1.5),lowest=low[k].min(),
                  apex=low[j],worst=worst[0],drift=drift,worst_at=m.time[worst[2]],min_gap=gap[k].min(),
                  slow=m.speed[j],free=free,flight=longest,peak=skew[limb][at],limb=limb,peak_at=m.time[at+1])
        out.append(item)
        if dump:
            print('%5.2f  %3d  p%.2f slow%3d  sole%5.2f  air%3d  slip%5.2f total%6.2f  %s %4d  @%.3f sep%.1f'%
                  (t,angle,item['phase'],item['slow'],low[j],1000*longest,item['worst'],drift,limb,item['peak'],item['peak_at'],item['min_gap']))
    bad=sum(x['bad']+x['skew'] for x in checks)
    atmin=min(x['low'] for x in checks)
    flat=np.array([x['load'] for x in out])
    row=dict(case=case,count=len(out),loaded=int(flat.sum()),frames=m.n,negative=atmin<0,failed=bad,min_angle=atmin,tests=checks,
             turns=out,lowest=low.min(),high=max(x['apex'] for x in out),peak=max(x['peak'] for x in out),
             drift=sum(x['drift'] for x in out),worst=max(x['worst'] for x in out),air=max(x['flight'] for x in out))
    print('%s  %d/%d  nearest %.3f..%.2fcm  max drift %.3f  total %.3f  air %.1fms  peak %d  bend %.2f  failed %d'%
          (case,row['loaded'],len(out),row['lowest'],row['high'],row['worst'],row['drift'],row['air']*1000,row['peak'],atmin,bad),flush=True)
    (OUT/(case+'.json')).write_text(json.dumps(row,indent=1,default=float))
    np.savez_compressed(OUT/(case+'.npz'),time=m.time,yaw=m.yaw,step=m.step,x=m.x,y=m.y,speed=m.speed,dt=m.dt,
                        left=left.low,right=right.low,slipL=left.slip,slipR=right.slip,gap=gap,
                        **{k:100.*v for k,v in m.P.items()},**{'rate_'+k:v for k,v in skew.items()})
    return row
if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('cases',nargs='+')
    parser.add_argument('--detail',action='store_true')
    parser.add_argument('--installed')
    opts=parser.parse_args()
    rows=[]
    for name in opts.cases:
        folder=ROOT/'QA'/'Standalone'/opts.installed/'Saved'/'Checks'/name if opts.installed else None
        rows.append(screen(name,opts.detail,folder))
    if any(x['negative'] or x['failed'] or x['lowest']<-.2 for x in rows):raise SystemExit(1)
