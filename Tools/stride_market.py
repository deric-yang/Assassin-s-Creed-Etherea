"""Inspect working UE characters on an ordinary route with -StreetBones.
Angles are tested in unscaled actor space. Contact coordinates map the
rendered footwear back onto the lane's tangent plane. No scale correction
is applied to the runner or in any of the other replay tools.
"""
from collections import defaultdict
from stride_replay import *

def read_actors(case):
    by=defaultdict(list)
    with (ROOT/'Saved/Checks'/case/'Skeleton.csv').open(encoding='utf-8-sig') as f:
        for item in csv.DictReader(f):
            if int(item['id']):by[int(item['id'])].append(item)
    return by

def restore(m):
    origin=np.stack([-m.baseY,m.baseZ,m.baseX],axis=1)*.01
    scale=np.stack([m.width,m.stature,m.width],axis=1)
    for key in m.P:m.P[key]=(m.P[key]-origin)/scale+origin
    return origin,scale

def shoe(r,m,origin,scale,s):
    a=np.deg2rad(m.angle)[:,None]
    p=r.skin(m,r.sock[s])
    x,y,z=np.moveaxis(p-origin[:,None],-1,0)
    L=z*np.cos(a)-x*np.sin(a)
    F=-z*np.sin(a)-x*np.cos(a)
    h=(y-L*m.slopeX[:,None]-F*m.slopeY[:,None])*m.stature[:,None]
    q=p[:,:,[0,2]]*m.width[:,None,None]+origin[:,None,[0,2]]*(1-m.width[:,None,None])
    ix=np.arange(m.n-1)
    mid=(h[:-1]+h[1:])*.5
    low=mid.argmin(1)
    slip=mag((q[1:]-q[:-1])[ix,low])
    return Note(side=s,lo=h.min(1)*100.,down=mid[ix,low]<.015,dx=slip*100.)

def report_actor(case,who,samples,control):
    outfit=samples[-1]['outfit']
    name=next((k for k in HUMANS if outfit.startswith('SK_'+k)),None)
    if name is None:raise ValueError(('unknown outfit',outfit))
    r,m=replay(case,who,name,version='Flow',samples=samples)
    O,S=restore(m)
    data=check(r,m)
    active=m.lane.astype(bool)
    if control:active[:]=True
    gap=np.abs(np.diff(m.time)-m.dt[1:])>.00045
    keep=(~gap)&active[:-1]&active[1:]
    worst=[]
    for k in r.names:
        if k=='pelvis' or not r.par[k]:continue
        local=inv(m.Q[r.par[k]])@m.Q[k]
        speed=np.rad2deg(mag(rv(inv(local[1:])@local[:-1])))/m.dt[1:]
        speed[gap]=-1.
        j=int(np.argmax(speed))
        worst.append(dict(bone=k,velocity=round(speed[j],2),at=m.labels[j],to=m.labels[j+1],when=m.time[j+1]))
    worst.sort(key=lambda x:-x['velocity'])
    record=dict(who=who,outfit=outfit,name=name,samples=m.n,on=int(active.sum()),
        bad=sum(u['bad'] for u in data),skew=sum(u['skew'] for u in data),
        high=round(max(u['high'] for u in data),2),tip=round(max(u['tip'] for u in data),2),
        velocity=worst[0]['velocity'],worst=worst[:4],clips=sorted(set(m.labels)),
        angle=data if any(u['bad'] or u['skew'] for u in data) else [])
    if not keep.any():return record
    flat=keep&(abs(m.slopeX[1:])+abs(m.slopeY[1:])<.008)
    feet=[shoe(r,m,O,S,s) for s in SIDES]
    lowest=np.minimum(*[u.lo for u in feet])
    runs=[]
    for foot in feet:
        for k in np.where(foot.down&keep)[0]:
            runs.append(dict(t=m.time[k+1],dx=round(foot.dx[k],3),side=foot.side,
                velocity=round(foot.dx[k]/m.dt[k+1],3),at=m.labels[k],to=m.labels[k+1],
                turn=round((m.angle[k+1]-m.angle[k]+180)%360.-180.,3),flat=bool(flat[k]),
                grade=round(float(np.hypot(m.slopeX[k+1],m.slopeY[k+1])),3)))
    runs.sort(key=lambda a:-a['velocity'])
    record.update(contacts=len(runs),suspended=int((active&(lowest>2.)).sum()),
                  low=round(float(lowest[active].min()),3),drift=runs[:8])
    if runs:
        sp=np.array([d['velocity'] for d in runs])
        record.update(slide=round(sp.max(),2),q99=round(np.percentile(sp,99),2),
                      fast=int((sp>48.).sum()),severe=int((sp>106.).sum()),sum_cm=round(sum(d['dx'] for d in runs),2))
    return record

def study(case,control=False):
    reports=[]
    for i,ss in read_actors(case).items():
        if len(ss)>8:reports.append(report_actor(case,i,ss,control))
    if not reports:raise ValueError('no street data '+case)
    if max(q['velocity'] for q in reports)<.01:raise ValueError('No evaluated poses. Discard this reference-only sample.')
    total=lambda k:sum(q.get(k,0) for q in reports)
    print(case,len(reports),'models',len(set(q['name'] for q in reports)),
        'frames',total('samples'),'bad',total('bad'),'skew',total('skew'),
        'lane',total('on'),'contact',total('contacts'),'fast',total('fast'),'severe',total('severe'),
        'suspended',total('suspended'),'cm',round(total('sum_cm'),2))
    for d in sorted(reports,key=lambda q:-q['velocity'])[:4]:
        print('peak',d['who'],d['name'],d['worst'][0])
    for d in sorted([d for d in reports if d.get('drift')],key=lambda q:-q['slide'])[:6]:
        print('drift',d['who'],d['name'],d['fast'],d['contacts'],d['drift'][0])
    (ROOT/'Saved/Checks'/case/'Market.json').write_text(json.dumps(reports,indent=2))
    return reports

if __name__=='__main__':
    for name in sys.argv[1:]:
        if name!='--baseline':study(name,'--baseline' in sys.argv)
