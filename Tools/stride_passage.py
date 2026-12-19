"""Check a walking passenger in the moving coordinate systems of both
the plank and ferry. The score uses the visible deck plane and ramp
planks, including the battens. Lashings and nails are not scored.
Units are cm and degrees."""
from stride_moor import *
from passage import MOLES

def voyage(case):
    r,m=replay(case)
    base=ROOT/'Saved'/'Checks'/case
    report=json.loads((base/'report.json').read_text(encoding='utf-8-sig'))
    joints=check(r,m)
    data=dict(route=report['pass'],case=case,frames=m.n,hinges=sum(j['n'] for j in joints),
        reversed=sum(j['bad'] for j in joints),lateral=sum(j['skew'] for j in joints),
        contacts=int(((m.mode==8)&(m.contact>0)).sum()),sections=[])
    assert hasattr(m,'tide'),'Needs a ramp trace with -RiverBones'
    walking=(m.mode==8)&np.isin(m.labels,['Rest','Walk'])&np.isin(m.phase,[1,4])
    counter=np.flatnonzero(walking)
    if not len(counter):raise RuntimeError('did not board '+case)
    segments=np.split(counter,np.where(np.diff(counter)>1)[0]+1)
    # Heel alignment during a moving roll is scored at the same vertex.
    records=[]
    for num,idx in enumerate(segments):
        if len(idx)<4:continue
        part=Note(n=len(idx),P={k:v[idx] for k,v in m.P.items()},Q={k:v[idx] for k,v in m.Q.items()})
        def worst(array,mask=None):
            if mask is not None:
                if not np.any(mask):return None
                array=np.where(mask,array,-1.e5)
            i=int(np.argmax(array))
            return [round(float(array[i]),3),round(float(m.time[idx[i]]),4),int(idx[i])]
        def transform(key):
            centre=np.column_stack([getattr(m,key+c)[idx] for c in 'xyz'])
            angles=np.column_stack([getattr(m,key+c)[idx] for c in ('yaw','pitch','roll')])
            return centre[:,None,:],np.array([canal.basis(*a) for a in angles]).transpose(0,2,1)
        origin,vessel=transform('h')
        axle,ramp=transform('p')
        span=m.span[idx,None]*110.
        d=int(m.dock[idx[0]])
        mooring=np.array(MOLES[d])*100.
        stage='out' if m.phase[idx[0]]==1 else 'back'
        root=np.column_stack((m.x[idx],m.y[idx],m.z[idx]))
        pelv=part.P['pelvis']@UE*100.
        x=np.arange(len(idx))
        dt=m.dt[idx]
        def step(a):return np.r_[.0,np.diff(a)]/dt
        run=dict(side=d,stage=stage,samples=len(idx),yaw=worst(abs(step(np.rad2deg(np.unwrap(np.deg2rad(m.yaw[idx])))))),
                 pelvis=worst(abs(step(pelv[:,2]))),speed=worst(np.r_[.0,mag(np.diff(root[:,:2],axis=0))]/dt))
        tab=dict(seconds=m.time[idx],clip=m.labels[idx],tide=m.tide[idx],dock=m.dock[idx],phase=m.phase[idx],step=m.step[idx],
                 x=m.x[idx],y=m.y[idx],z=m.z[idx],yaw=m.yaw[idx],pelvis=pelv[:,2])
        grounded=[]
        for side in 'lr':
            pt=r.skin(part,r.sock[side])@UE*100.
            h=(pt-origin)@vessel
            p=(pt-axle)@ramp
            # Truncate contact planes at their actual support boundaries.
            quay=np.maximum(-36.-pt[:,:,2],-1.e5)
            quay=np.minimum(quay,(pt[:,:,0]*(-1. if not d else 1.))-920.)
            quay=np.minimum(quay,135.-np.abs(pt[:,:,1]-mooring[1]))
            deck=np.minimum.reduce((67.-h[:,:,2],77.7-abs(h[:,:,1]),157.-abs(h[:,:,0])))
            bridge=np.minimum.reduce((-p[:,:,2],p[:,:,0],span-p[:,:,0],40.-abs(p[:,:,1])))
            # PassageBridge has six 34 mm anti-slip planks, centres at
            # 5,25,...105 cm on a 110 cm ramp that stretches with the tide.
            flat=bridge.copy()
            scale=m.span[idx,None]
            off=p[:,:,0]/scale
            closest=np.clip(np.rint((off-5.)/20.),0.,5.)*20.+5.
            batten=np.minimum.reduce(((1.7-np.abs(off-closest))*scale,39.5-abs(p[:,:,1]),1.85-p[:,:,2]))
            bridge=np.maximum(bridge,batten)
            planes=np.stack([quay,bridge,deck])
            which=planes.argmax(0)
            solid=planes.max(0)
            j=solid.argmax(1)
            depth=solid[x,j]
            choose=which[x,j]
            on=depth>=-1.53
            grounded.append(depth)
            k=((solid[:-1]+solid[1:])*.5).argmax(1)
            active=on[1:]&on[:-1]&(choose[1:]==choose[:-1])
            i=x[1:]
            dif=np.stack([np.diff(v,axis=0)[i-1,k] for v in (pt,p,h)])[choose[1:],i-1]
            dist=mag(dif[:,:2])
            sliding=np.r_[0.,np.where(active,dist,.0)]
            leg={k:inv(part.Q[r.par[k+'_'+side]])@part.Q[k+'_'+side] for k in ('thigh','calf','foot')}
            speed={k:np.r_[0.,np.rad2deg(mag(rv(inv(v[:-1])@v[1:])))]/dt for k,v in leg.items()}
            plain=np.maximum.reduce((quay,flat,deck)).max(1)
            run[side]=dict(depth=worst(depth),plain=worst(plain),batten=worst(batten.max(1)),sliding=worst(sliding),planted=int(on.sum()),lean=worst(speed['thigh']),
                knee=worst(speed['calf']),ankle=worst(speed['foot']))
            for k,v in dict(depth=depth,drift=sliding,floor=choose,plain=plain,**speed).items():tab[side+k]=v
        run['air']=worst(-np.maximum(*grounded))
        data['sections'].append(run)
        for values in zip(*tab.values()):records.append(values)
    with (base/'Footboards.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(tab);w.writerows(records)
    (base/'Footboards.json').write_text(json.dumps(data,indent=2))
    print(case,data['route'],data['hinges'],data['reversed'],data['lateral'],data['contacts'],flush=True)
    for run in data['sections']:
        print(run['side'],run['stage'],run['air'],run['yaw'][0],run['pelvis'][0],
            *[(s,run[s]['depth'],run[s]['sliding'][0],int(max(run[s][k][0] for k in ['knee','lean','ankle']))) for s in 'lr'],flush=True)
    return data

if __name__=='__main__':
    for name in sys.argv[1:]:voyage(name)
