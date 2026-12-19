"""Use the rendered pose from each frame. Measure reversals, rotation
speed and losses of planted contact together, including rapid stops.
"""
from stride_replay import *
import sys

def audit(case):
    r,m=replay(case)
    dt=m.dt[1:]
    swing=[]
    for k in ('calf','thigh','foot','upperarm','lowerarm'):
        for side in SIDES:
            name=k+'_'+side
            local=inv(m.Q[r.par[name]])@m.Q[name]
            measure=np.rad2deg(rv(inv(local[:-1])@local[1:]))
            omega=measure/dt[:,None]
            peak=mag(omega)
            turns=mag(np.diff(omega,axis=0))/((dt[1:]+dt[:-1])*.5)
            for i in np.argsort(peak)[-23:][::-1]:
                swing.append(dict(name=name,t=round(m.time[i+1],5),before=m.labels[i],after=m.labels[i+1],
                    angle=round(mag(measure[i]),3),velocity=round(peak[i],2),speed=round(m.speed[i+1],1),
                    age=round(m.blend[i+1],4),step=round(m.step[i+1],4),dt=dt[i]))
            if k=='calf' and side=='l':allrate=peak.copy();acc=turns.copy()
            else:allrate=np.maximum(peak,allrate);acc=np.maximum(acc,turns)
    swing.sort(key=lambda w:-w['velocity'])
    window=(m.blend[1:]<1)|(m.labels[1:]=='Rest')|(m.blend[:-1]<1)
    stages={}
    for label,indices in [('all',dt>0),('switch',window),('stride',~window)]:
        if not indices.any():continue
        v=allrate[indices]
        stages[label]=dict(rate=np.round(np.percentile(v,[50,95,99,100]),1).tolist(),
            over=int((v>1060).sum()),turn=np.round(np.percentile((allrate*dt)[indices],[95,99,100]),2).tolist(),
            acc=np.round(np.percentile(acc[indices[:-1]],[95,99,100])).tolist())
    # Flat slab and Rainbow Bridge only. Profile the latter under each
    # vertex since an airborne runner can be above several pitches at once.
    # Use riser_review on stairs and dedicated event reviews for shows.
    field=None
    if case.startswith('strideStreet'):
        from stride_span import crown24
        assert (abs(m.y)<230).all() and (abs(m.x)<4000).all()
        field=lambda p:crown24(p[:,:,2])
    contact=list(stance(r,m,field))
    drift=np.array([q.dx[q.down].sum()*100 for q in contact])
    peakSlide=float(max([0.]+[float(max(q.dx[q.down]))*100 for q in contact if q.down.any()]))
    low=np.minimum(*[q.lo*100 for q in contact])
    lim=check(r,m)
    ok=all(w['bad']==w['skew']==0 for w in lim)
    path=ROOT/'Saved/Checks'/case/'Switch.json'
    data=dict(case=case,legs=lim,speeds=stages,slide_cm=drift.round(3).tolist(),peak_slip_cm=peakSlide,
              floor=np.percentile(low,[0,99,100]).round(2).tolist(),worst=swing,samples=m.n)
    path.write_text(json.dumps(data,indent=2))
    print(case,m.n,ok,'max d/s',stages['all']['rate'][2:],'count',stages['all']['over'],
         'switch',stages.get('switch',{'rate':[]})['rate'][2:],'peak slide',round(peakSlide,2),'sum',drift.round(2),'floor',data['floor'],flush=True)
    print('worst',[(w['name'],float(w['t']),float(w['velocity']),str(w['before']),str(w['after'])) for w in swing[:3]],flush=True)
    return data
if __name__=='__main__':
    for name in sys.argv[1:]:audit(name)
