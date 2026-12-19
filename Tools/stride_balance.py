"""Whole-session shoe contact report. Input is stride_tack.py's measured
foot heights and displacements on a flat test bay. A toe which rolls onto
the next support point counts by the lowest vertex at each instant. Also
report the stricter same-vertex time in the turn windows from stride_tack.
"""
from stride_tack import OUT,spans
import json
import numpy as np
def audit(case,display=True):
    p=dict(np.load(OUT/(case+'.npz')))
    summary=json.loads((OUT/(case+'.json')).read_text())
    t=p['time'];v=p['speed']
    lr=[p['left'],p['right']]
    near=np.minimum(*lr)
    slow=v<177.
    ground=near<=1.5
    rates={k:v for k,v in p.items() if k.startswith('rate_')}
    def window(mask):
        return max([(float(t[b]-t[a]),float(t[a])) for a,b in spans(mask[:-1]&mask[1:])],default=(0.,0.))
    def column(k):
        foot=p[k+'_l']-p[k+'_r']
        axis=np.deg2rad(p['yaw'])
        lateral=np.column_stack([np.cos(axis),axis*0,np.sin(axis)])
        straight=(v>120.)&(abs(np.gradient(np.unwrap(axis),t))<.4)
        if not straight.any():return []
        return np.quantile(np.sum(foot*lateral,axis=1)[straight],[.05,.5,.95]).round(2).tolist()
    drift=[]
    for z,key in zip(lr,'LR'):
        slide=p['slip'+key]
        down=(z[1:]+z[:-1])*.5<1.5
        for a,b in spans(down):
            drift.append((float(slide[a:b].sum()),float(t[a]),float(t[b]),key,float(slide[a:b].max())))
    drift.sort(reverse=True)
    ticks=slow&(~ground)
    intervals=[dict(first=round(float(t[a]),4),last=round(float(t[b-1]),4),highest=round(float(near[a:b].max()),3),
        slowest=int(v[a:b].min()),fastest=int(v[a:b].max())) for a,b in spans(ticks)]
    speed=max((float(x.max()),k[5:],float(t[x.argmax()+1])) for k,x in rates.items())
    report=dict(case=case,frames=len(t),reverse=summary['negative'],min_deg=summary['min_angle'],
        signed_fail=summary['failed'],lowest_cm=float(near.min()),samples_below_177=int(slow.sum()),above_15mm=int(ticks.sum()),
        off=intervals,longest_slow=window(ticks),longest=window(~ground),
        drift_cm=drift[:8],accumulated=sum(x[0] for x in drift),peak=speed,knee_cm=column('calf'),ankle_cm=column('foot'),
        same_vertex=summary['air'])
    # A planted surface can have zero drift and still change feet on
    # consecutive frames. Flag short load-bearing intervals independently
    # of contact distance. The 70 ms threshold is a review aid. A brief
    # running contact and a spurious shuffle need separate visual review.
    dt=np.maximum(np.diff(t),1.e-4)
    loaded=np.column_stack(lr)<1.5
    alone=loaded.sum(axis=1)==1
    quick=[]
    for i,k in enumerate('LR'):
        for a,b in spans(loaded[:,i]):
            if not a or b>=len(t) or not alone[a:b].any():continue
            duration=t[b-1]-t[a]+dt[a-1]
            if duration<.07:
                quick.append(dict(foot=k,start=float(t[a]),stop=float(t[b-1]),duration=float(duration),speed=float(v[a])))
    exchange=np.flatnonzero(np.diff(loaded.astype(int),axis=0).prod(axis=1)==-1)
    swings=np.maximum(p['slipL'],p['slipR'])/dt
    hip=np.abs(np.diff(p['pelvis'][:,1])/dt)
    def peak_at(vals):
        return float(vals.max()),float(t[1+vals.argmax()])
    report.update(brief=sorted(quick,key=lambda q:q['start']),switches=t[exchange+1].tolist(),
                  peak_swing_cm_s=peak_at(swings),peak_pelvis_cm_s=peak_at(hip))
    (OUT/(case+'Support.json')).write_text(json.dumps(report,indent=1))
    if display:
        print('%-29s %3d/%d slow missing, %3dms at %5.2f, %3dms all, %.3fcm at %.2f, total %.3f, %4d %s@%.2f knee %s  short %d, switches %d'%
            (case,ticks.sum(),slow.sum(),1000*report['longest_slow'][0],report['longest_slow'][1],1000*report['longest'][0],
            drift[0][0],drift[0][1],report['accumulated'],*speed,report['knee_cm'],len(quick),len(exchange)),flush=True)
    return report
if __name__=='__main__':
    import sys
    for name in sys.argv[1:]:
        for file in sorted(OUT.glob(name+'.npz')):audit(file.stem)
