"""Readback of the in-engine bones at all transitions. Reports the signed
hinge in its local flexion plane, overflex, camera safety and discontinuities.
"""
from stride_replay import *
import sys
def measure_channel(name,strict=False):
    r,m=replay(name)
    report=json.loads((ROOT/'Saved/Checks'/name/'report.json').read_text(encoding='utf-8-sig'))
    a=np.genfromtxt(ROOT/'Saved/Checks'/name/'Channel.csv',delimiter=',',names=True)
    assert len(a)==m.n and np.allclose(a['time'],m.time,atol=1.e-4)
    q=check(r,m)
    labels=m.labels
    trips=[]
    wx=np.where(labels[:-1]!=labels[1:])[0]+1
    for k in r.names:
        p=r.par[k]
        if not p or p=='root':continue
        local=inv(m.Q[p])@m.Q[k]
        dif=np.rad2deg(mag(rv(inv(local[1:])@local[:-1])))
        dt=m.dt[1:]
        j=int(np.argmax(dif/dt))
        trips.append(dict(k=k,speed=int(np.max(dif/dt)),max_deg=int(np.max(dif)),
                       frame=j+2,clip=labels[j+1],first=labels[j]))
    trips.sort(key=lambda x:-x['speed'])
    tread=(m.mode==19)&(m.blend>.99)
    loc=(a['cameraZ']!=0)&tread
    water_at=-185
    def describe(v):return np.round(np.percentile(v,[0,5,50,95,100]),3).tolist()
    data=dict(case=name,frames=m.n,seconds=round(m.t,3),pass_route=report['pass'],elbows_and_knees=sum(x['n'] for x in q),
              reversed=sum(x['bad'] for x in q),lateral=sum(x['skew'] for x in q),
              flexion_max=round(max(d['high'] for d in q),3),minimum_deg=round(min(d['low'] for d in q),3),
              limb_turns=trips[:6],transitions=[(int(i+1),labels[i],round(float(m.time[i]),3)) for i in wx],
              counts={k:int(np.sum(labels==k)) for k in set(labels)})
    if np.any(loc):
        data['eye_over_water_cm']=describe(a['cameraZ'][loc]-water_at)
    if np.any(tread):
        data['head_over_water_cm']=describe(m.P['Head'][tread,1]*100-water_at)
    if np.any(m.mode==20):
        g=(m.mode==20)&(a['gap']>42.89)&(a['gap']<43.11)&(m.blend>.99)
        if g.sum()>3:
            # Only on the flat with neither a projecting eave nor a pivot.
            g&=np.abs(np.gradient(np.unwrap(np.deg2rad(a['yaw']))))<.001
            v=np.deg2rad(a['yaw'][g])
            points=np.column_stack([-a['y'][g],a['z'][g],a['x'][g]])
            plane=np.column_stack([-np.sin(v),v*0,np.cos(v)])
            if len(v):
                contact=[]
                for s in SIDES:
                    hand=r.skin(m,r.weight(['hand_'+s])>.58)[g]
                    foot=r.skin(m,r.sock[s])[g]
                    for mesh in (hand,foot):
                        gap=(plane[:,None,:]*(mesh*100-points[:,None,:])).sum(2).max(axis=1)-43.
                        contact.append(gap)
                data['planar_samples']=int(len(v))
                data['toe_clearance_cm']=describe(-np.maximum(contact[1],contact[3]))
                data['hand_clearance_cm']=describe(-np.maximum(contact[0],contact[2]))
    print(name,m.n,report['pass'],data['reversed'],data['lateral'],data['flexion_max'],trips[0],data.get('toe_clearance_cm'))
    if strict:
        assert data['pass_route'] and not data['reversed'] and not data['lateral'] and data['flexion_max']<=155.
    (CACHE/(name+'.json')).write_text(json.dumps(data,indent=2))
    return data
if __name__=='__main__':
    for n in sys.argv[1:]:measure_channel(n)
