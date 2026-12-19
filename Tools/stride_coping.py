"""Report the final UE palm trajectories relative to the surveyed quay.
The two planes at the last successful landing ignore rope, cracks and
ornamental boards. A real mesh intersection cannot be inferred from these
planes at a stepped bank. Units are cm, degrees, seconds.
"""
from stride_channel import *
def analyze(name):
    r,m=replay(name)
    out=ROOT/'Saved/Checks'/name
    a=np.genfromtxt(out/'Channel.csv',delimiter=',',names=True)
    assert len(a)==m.n and np.allclose(a['time'],m.time,atol=1.e-4)
    report=json.loads((out/'report.json').read_text(encoding='utf-8-sig'))
    q=check(r,m)
    data=dict(route=name,success=report['pass'],bent=sum(z['bad'] for z in q),
        lateral=sum(z['skew'] for z in q),samples=sum(z['n'] for z in q))
    crest=np.flatnonzero(m.mode==21)
    glide=np.flatnonzero(m.mode==19)
    mask=np.zeros(len(a),bool)
    if len(glide):crest=crest[crest>glide[-1]]
    if len(glide) and len(crest):
        j=crest[0]
        data.update(first_lift_sec=round(float(m.time[j]),4),previous=str(m.labels[j-1]))
        mask=(m.time>=m.time[j]-1.1)&(m.time<=m.time[j]+1.75)
        if 'lipX' in a.dtype.names:
            lip=np.array([a[k][j] for k in ('lipX','lipY','lipZ')])
            face=np.array([a[k][j] for k in ('inX','inY')])
            data.update(lip=lip.tolist(),facing=face.tolist())
            down=m.mode==19
            coast=np.flatnonzero((a['coast']>.5)&down&mask)
            data['brake_sec']=round(float(m.time[j]-m.time[coast[0]]),4) if len(coast) else 0.
        elif 'EastFleet' in name:
            lip=np.array([-1272.5,-2120.3643,5.]);face=np.array([-1.,0.])
        else:raise ValueError('Recapture '+name+' with lip markers enabled')
    else:
        mask=(m.mode==20)|(m.mode==21)
    def worst(score,active):
        at=np.where(active)[0]
        if not len(at):return None
        ix=at[score[at].argmax()]
        return [round(float(score[ix]),4),round(float(m.time[ix]),4),str(m.labels[ix])]
    # Compare a fixed time window at each ledge even if the authored
    # phase is retimed. The wrist location is in world space. Forearm
    # and wrist angles are relative to their animated parent.
    entry=np.flatnonzero((m.mode==21)&np.isin(m.labels,['Crown','Vault']))
    starts=entry[np.r_[True,np.diff(entry)>1]] if len(entry) else []
    data['changes']=[]
    for start in starts:
        transfer=(m.time>=m.time[start])&(m.time<m.time[start]+.384)&(m.mode==21)
        sample={'time':float(m.time[start]),'clip':str(m.labels[start])}
        for side in SIDES:
            title='hand_'+side
            velocity=np.r_[0.,mag(np.diff(m.P[title],axis=0))*100./m.dt[1:]]
            sample['cm_per_sec_'+side]=worst(velocity,transfer)
            for k in ('lowerarm_'+side,title):
                local=inv(m.Q[r.par[k]])@m.Q[k]
                degrees=np.r_[0.,np.rad2deg(mag(rv(inv(local[1:])@local[:-1])))/m.dt[1:]]
                sample['deg_per_sec_'+k]=worst(degrees,transfer)
        data['changes'].append(sample)
    for side in SIDES:
        bones=['clavicle','upperarm','lowerarm','hand']
        keys=[k+'_'+side for k in bones]
        for parent,k in zip(keys,keys[1:]):
            local=inv(m.Q[parent])@m.Q[k]
            speed=np.r_[0.,np.rad2deg(mag(rv(inv(local[1:])@local[:-1])))/m.dt[1:]]
            data[k]=worst(speed,mask)
        if 'first_lift_sec' in data:
            hand=r.skin(m,r.weight([keys[-1]])>.58)@UE*100.
            diff=hand-lip
            depth=diff[:,:,:2]@face
            z=diff[:,:,2]
            # Signed distance, positive inside the idealized solid.
            entry=np.minimum(depth,-z).max(1)
            data['water_'+side]=worst(entry,mask&(m.mode==19))
            data['wall_'+side]=worst(entry,mask&(m.mode==21))
            fixed=(np.isin(m.labels,['Crown','Vault']))&(m.mode==21)&(np.arange(m.n)>=j)&(m.age>.204)&(m.age<(.414 if side=='l' else .348))
            if np.any(fixed):
                p=m.P[keys[-1]][fixed]*100.
                contact=entry[fixed]
                data['support_'+side]=dict(n=int(fixed.sum()),deep=round(float(max(contact)),4),
                    gap=round(float(-min(contact)),4),drift=round(float(mag(p-p[0]).max()),4))
            data['exchange_'+side]=worst(speed,(m.time>=m.time[j]-.042)&(m.time<=m.time[j]+.042))
    (out/'Coping.json').write_text(json.dumps(data,indent=2))
    print(name,report['pass'],data['samples'],data['bent'],data['lateral'],data.get('brake_sec'),*[
        (k, data[k][0]) for k in ('lowerarm_l','lowerarm_r','water_l','water_r','wall_l','wall_r') if data.get(k)],flush=True)
    return data
if __name__=='__main__':
    rows=[analyze(n) for n in sys.argv[1:]]
    print('Total',sum(x['samples'] for x in rows))
    assert all(x['success'] and not x['bent'] and not x['lateral'] for x in rows)
