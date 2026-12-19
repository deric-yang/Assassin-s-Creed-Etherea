"""Check camera visibility through recorded ferry hulls and large lanterns.
Each ray uses the actual UE eye and bone at the same probe tick. An eye
lagging the body by one game tick is included in the measurement.
"""
from stride_fleet import *

def sight(case,verbose=False):
    folder=ROOT/'Saved/Checks'/case
    _,m=replay(case)
    data=np.genfromtxt(folder/'Channel.csv',names=True,delimiter=',')
    assert np.allclose(data['frame'],m.frame)
    look=np.stack([data['camera'+q] for q in 'XYZ'],axis=1)
    targets=['Head','neck_01','spine_03','upperarm_l','upperarm_r']
    focus=np.stack([m.P[b]@UE*100. for b in targets],axis=1)
    fleet=defaultdict(list);indices={int(x):i for i,x in enumerate(m.frame)}
    with (folder/'Fleet.csv').open(encoding='utf-8-sig') as f:
        for d in csv.DictReader(f):
            i=indices[int(d['frame'])]
            scale=np.array([float(d[k]) for k in ('sx','sy','sz')])
            if min(scale)<.008:continue
            mat=np.array(canal.basis(*[float(d[k]) for k in ('yaw','pitch','roll')])).T/scale
            shift=np.array([float(d[k]) for k in ('x','y','z')])
            fleet[d['i'],d['mesh']].append((i,(look[i]-shift)@mat,(focus[i]-look[i])@mat))
    cases=[];blocked=np.zeros((m.n,len(targets)),bool);wide=blocked.copy()
    for (index,name),values in fleet.items():
        f,eye,ray=(np.array(z) for z in zip(*values))
        shape=vessel(name)
        a=np.ascontiguousarray(np.repeat(eye,len(targets),axis=0))
        b=np.ascontiguousarray(ray.reshape(-1,3))
        hit,dist,uv=shape.tree.intersect_ray_first(shape.v,shape.f,a,b)
        row=np.where((hit>=0)&(dist<1.),dist,2.).reshape(len(f),-1)
        anyhit=(row<1.).any(1)
        if not np.any(anyhit):continue
        blocked[f]|=row<1.
        if 'Lamp' not in name:wide[f]|=row<1.
        if verbose:print(case,index,name,anyhit.sum(),int((row[:,0]<1.).sum()),np.round([m.time[f[anyhit][0]],m.time[f[anyhit][-1]]],2))
        for i,x in zip(f[anyhit],row[anyhit]):
            cases.append(dict(frame=int(m.frame[i]),sec=round(float(m.time[i]),4),mesh=name,id=index,
                      **{k:round(v,4) if v<1. else '' for k,v in zip(targets,x)}))
    with (folder/'Sight.csv').open('w',encoding='utf8',newline='') as f:
        out=csv.DictWriter(f,['frame','sec','mesh','id']+targets);out.writeheader();out.writerows(sorted(cases,key=lambda x:x['frame']))
    close=mag(look-focus[:,0])
    def count(a):return dict(head=int(a[:,0].sum()),neck=int(a[:,1].sum()),all=int(a.all(1).sum()))
    v=dict(frames=m.n,any=count(blocked),hulls=count(wide),range_cm=round(float(close.min()),2))
    (folder/'Sight.json').write_text(json.dumps(v,indent=2))
    print(case,v,flush=True)
    return v
if __name__=='__main__':
    for s in sys.argv[1:]:sight(s,True)
