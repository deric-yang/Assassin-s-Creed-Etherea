"""Produce one animation bank per skeleton and a matching motion ledger.
Every track is baked to 60 samples/second before import into UE.
"""
from stride_carry import *
from stride_grasp import add
import csv,sys
def motion_source(m):
    d=dict(seconds=m.t,frames=m.n)
    if hasattr(m,'take'):
        t=m.take
        d.update(source=t.key,input_fps=t.source_fps,input_frames=t.frames,speed_mps=m.speed,source_centre=t.centre)
    if hasattr(m,'metadata'):d.update(m.metadata)
    return d
def sample_time(m):
    if np.max(np.abs(np.diff(m.time)-1./60.))<1.e-6 and abs(m.time[-1]-(m.n-1)/60.)<1.e-6:return m
    frames=round(m.t*60.)
    times=np.arange(frames+1)/60.
    old_times=times*(m.time[-1]/times[-1])
    q={k:Slerp(m.time,R.from_matrix(v))(np.clip(old_times,m.time[0],m.time[-1])).as_matrix() for k,v in m.Q.items()}
    p={k:CubicSpline(m.time,v,axis=0)(old_times) for k,v in m.P.items()}
    n=Note(**vars(m))
    n.Q=q;n.P=p;n.n=frames+1;n.time=times;n.t=times[-1]
    return n
def pack(r,clips,folder='Flow',file=None):
    doc=deepcopy(r.g.doc);buf=bytearray(r.g.binary)
    doc['animations']=[]
    records={};walls=[]
    for motion in clips:
        m=sample_time(motion)
        data=dict(name=m.clip,channels=[],samplers=[])
        key=add(doc,buf,m.time,'SCALAR',None)
        def register(k,kind,a,desc):
            idx=add(doc,buf,a,desc,None)
            data['channels'].append(dict(sampler=len(data['samplers']),target=dict(node=r.node[k],path=kind)))
            data['samplers'].append(dict(input=key,output=idx,interpolation='LINEAR'))
        register('pelvis','translation',m.P['pelvis'],'VEC3')
        peaks={}
        for k in r.names:
            if k=='root':continue
            local=inv(m.Q[r.par[k]])@m.Q[k]
            out=R.from_matrix(local).as_quat()
            delta=np.sum(out[1:]*out[:-1],axis=1)
            out[1:]*=np.cumprod(np.where(delta<0.,-1.,1.))[:,None]
            register(k,'rotation',out,'VEC4')
            ang=np.rad2deg(mag(rv(inv(local[:-1])@local[1:])))
            peaks[k]=[round(float(ang.max()),3),int(ang.argmax())]
            walls.append(dict(name=r.name,clip=m.clip,bone=k,delta_deg=peaks[k][0],frame=peaks[k][1]))
        records[m.clip]=dict(motion_source(m),peak=max(peaks.values()))
        doc['animations'].append(data)
    dest=CAST/r.name/'Prepared'/folder
    dest.mkdir(parents=True,exist_ok=True)
    name=file or r.name
    sha=serialize(doc,buf,dest/(name+'.glb'))
    report=dict(model=r.name,bind=r.version,sha256=sha,animations=records)
    (dest/'motion.json').write_text(json.dumps(report,indent=2,default=float))
    # Check the serialized channels against the original FK samples.
    if name==r.name:
        test=Rig(name,folder)
        for raw in clips:
            m=test.read(raw.clip);want=sample_time(raw)
            corrected=r.fk(want.Q,want.P['pelvis'])
            err=max(float(abs(corrected[k]-m.P[k]).max()) for k in r.names)
            if err>.000157:raise ValueError((name,raw.clip,err))
    return walls,report
def actions(name):
    hero=name=='FerryRunner'
    r=Rig(name,'Rover' if hero else None)
    clips=[]
    for o,label in moves(name):
        if hero and label in ('Sail','Float','Land'):continue
        if hero and label in ('Walk','Jog','Run'):
            cut=dict(Walk='Stride',Jog='Canter',Run='Flight')[label]
            m=fit(r,*CUTS[cut],label=label)
        elif label in ['Walk','Carry','Push']:
            m=market(r,label)
        else:
            m=correct(r,o,o.read(label),hero)
            m.metadata=dict(source=o.version+' / '+label,operation='Anatomical re-articulation')
        clips.append(m)
    if hero:
        from stride_jump import leaps
        clips.extend(leaps(r))
        from stride_swim import swim
        clips.extend([swim(r),swim(r,True)])
        from stride_bank import rise, shallow, wall
        from stride_crawl import crawl
        from stride_vault import vault
        from stride_bracket import brace
        clips.extend([wall(r),wall(r,True),rise(r),vault(r),shallow(r),crawl(r),brace(r)])
        from stride_ease import revise
        clips=[revise(r,sample_time(m)) for m in clips]
    return r,clips
def build(cast):
    out=[];checks=[];gaits=[];index={}
    for name in cast:
        start=time.time()
        r,clips=actions(name)
        rows,report=pack(r,clips)
        out+=rows
        for m in clips:
            checks+=check(r,m)
            if hasattr(m,'take'):gaits.append(metrics(r,m,m.speed,m.speed))
        index[r.name]={m.clip:round(100*m.speed,6) for m in clips if hasattr(m,'speed')}
        print(r.name,len(clips),report['sha256'][:10],round(time.time()-start,1),flush=True)
    tag='Actors' if set(cast)==set(HUMANS) else 'Subset'
    (CACHE/(tag+'Steps.json')).write_text(json.dumps(gaits,indent=2,default=float))
    out.sort(key=lambda x:-x['delta_deg'])
    with (CACHE/(tag+'Turns.csv')).open('w',encoding='utf8',newline='') as stream:
        wr=csv.DictWriter(stream,fieldnames=out[0].keys());wr.writeheader();wr.writerows(out)
    write(checks,tag+'Joints')
    if tag=='Actors':
        (ROOT/'Content/River/Data/Gaits.json').write_text(json.dumps(index,indent=2))
        (ROOT/'Design/flow.json').write_text(json.dumps({k:'Flow' for k in HUMANS},indent=2))
if __name__=='__main__':build(sys.argv[1:] or sorted(HUMANS,key=style_of))
