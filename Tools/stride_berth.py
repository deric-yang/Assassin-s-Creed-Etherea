"""Read back the water exit from a dressed replay at its actual frame rate.
Project points on the local collision surfaces, with a separate measure
of how far a vertex moves between consecutive frames of the push.
"""
from stride_touch import *

def readout(case,detail=False):
    folder=ROOT/'Saved/Checks'/case
    report=json.loads((folder/'report.json').read_text(encoding='utf-8-sig'))
    a=np.genfromtxt(folder/'Channel.csv',delimiter=',',names=True)
    r,m=replay(case)
    rows=np.fromfile(folder/'Seams.bin','<f4').reshape(-1,report['seam_floats'])
    assert len(rows)==m.n and np.allclose(rows[:,0],m.frame)
    where=np.flatnonzero(m.mode==21)
    if len(where)==0:raise ValueError(f'{case} never left the water')
    start=where[np.r_[True,np.diff(where)>1]][-1]
    where=where[where>=start]
    t=where[where>0]
    rates={}
    for k,parent in r.par.items():
        if not parent or parent=='root':continue
        q=inv(m.Q[parent])@m.Q[k]
        d=np.rad2deg(mag(rv(inv(q[t-1])@q[t])))
        i=np.argmax(d/m.dt[t])
        rates[k]=dict(deg_s=round(float(d[i]/m.dt[t[i]]),2),phase=m.labels[t[i]],
                      frame=int(m.frame[t[i]]),degrees=round(float(np.max(d)),3))
    rates=dict(sorted(rates.items(),key=lambda v:-v[1]['deg_s']))
    results=dict(case=case,pass_route=report['pass'],resets=report['resets'],speed=rates,
        moves=list(dict.fromkeys(m.labels[t])),entrance=round(float(m.time[start]),4))
    joint=check(r,m)
    results.update(frames=len(m.labels),reversed=sum(q['bad'] for q in joint),
                   lateral=sum(q['skew'] for q in joint))
    phase=where[m.labels[where]=='Springboard']
    if not len(phase):
        print(case,results['moves'],'no high contact',flush=True)
        (folder/'Quay.json').write_text(json.dumps(results,indent=2))
        return results
    lip=np.array([a[k][start] for k in ('lipX','lipY','lipZ')])
    face=np.array([a[k][start] for k in ('inX','inY')])
    data={}
    trace={'frame':m.frame[phase],'t':m.age[phase]}
    origin=np.array([a[k][start] for k in ('x','y','z')])
    results.update(lip=lip.tolist(),height_cm=round(lip[2]-origin[2],2),
                   approach_cm=round(float((lip-origin)[:2]@face),2))
    slim=Note(n=len(phase),Q={k:v[phase] for k,v in m.Q.items()},P={k:v[phase] for k,v in m.P.items()})
    for side in ('r','l'):
        for kind in ('hand','toe','knee'):
            key=kind+'_'+side
            if kind=='hand':
                pts=fingertips(m,phase,rows,side)
            else:
                ix=r.sock[side] if kind=='toe' else r.weight(['calf_'+side,'thigh_'+side])>.56
                pts=r.skin(slim,ix)@UE*100.
            dp=(pts-lip)[:,:,:2]@face
            height=pts[:,:,2]-lip[2]
            depth=solid(pts,lip)
            trace[key]=depth
            plane=np.minimum(dp,-height).max(1)
            rec=dict(max_box_cm=round(float(depth.max()),3),max_face_cm=round(float(plane.max()),3),
                nearest_cm=round(float(np.abs(depth).min()),3),peak_t=round(float(m.age[phase[depth.argmax()]]),5))
            above=m.age[phase]<.64
            k=np.argmax(dp,axis=1)
            trace[key+'_z']=height[np.arange(len(height)),k]
            trace[key+'_face']=dp.max(1)
            if kind=='toe':
                # Keep the same toe vertex for a pair of frames, including
                # the vertical component. A wall contact supports a spring.
                u=(dp[1:]+dp[:-1])*.5
                k=u.argmax(1)
                drift=mag(np.diff(pts,axis=0)[np.arange(len(k)),k])
                contact=(u.max(1)>-.55)&(height[1:,0]<-3.)&((depth[1:]+depth[:-1])> -1.1)
                span=1000*m.dt[phase[1:]][contact].sum()
                rec.update(push_ms=round(float(span),1),travel_cm=round(float(drift[contact].sum()),3),
                           peak_slide_cm=round(float(drift[contact].max(initial=0)),3))
            if kind=='hand':rec['touch_ms']=round(float(1000*m.dt[phase][above&(depth>-.85)].sum()),1)
            data[key]=rec
    results['edges']=data
    with (folder/'Quay.csv').open('w',newline='') as f:
        out=csv.writer(f)
        out.writerow(trace)
        out.writerows(np.column_stack(list(trace.values())).round(4))
    (folder/'Quay.json').write_text(json.dumps(results,indent=2))
    print(case,results['moves'],next(iter(rates.items())),list(data[k]['max_box_cm'] for k in data),
          *[(v['push_ms'],v['travel_cm']) for k,v in data.items() if 'push_ms' in v],flush=True)
    if detail:print(json.dumps(data,indent=2))
    return results

if __name__=='__main__':
    for name in sys.argv[1:]:
        readout(name)
