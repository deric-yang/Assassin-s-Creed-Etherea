"""Knee speed, pelvis, rail contact and the first seconds above the mill race.
Use the actual rendered skeleton as recorded by -RiverBones. Data for the
towpath crosspiece are in the cooked collision, not a uniform practice box.
"""
from stride_replay import *
from pathlib import Path

def bounds():
    # -22.27 m is the position reached by Crest on the near rail.
    return -2227.0,91.6

def profile(name):
    r,m=replay(name)
    edge,top=bounds()
    # Include the last part of the roll and first part of free flight.
    scope=np.where((m.x<=edge+.3)&(m.x>=edge-166.)&(m.labels!='Vault'))[0]
    if len(scope)<4:
        raise ValueError('Expected a crossing from the mill towpath at x=-22.27')
    peak=lambda v: int(scope[np.argmax(np.abs(v[scope]))])
    z=m.P['pelvis'][:,1]*100.
    rate=np.r_[0.,np.diff(z)]/m.dt.clip(.0001)
    hip=peak(np.maximum(0.,rate))
    result=dict(peak_lift_cm_s=round(max(0.,rate[hip]),3),peak_lift_at=hip+1)
    for s in 'lr':
        leg=inv(m.Q['thigh_'+s])@m.Q['calf_'+s]
        turn=np.r_[0.,np.rad2deg(mag(rv(inv(leg[1:])@leg[:-1])))]
        speed=turn/m.dt.clip(.0001)
        k=peak(speed)
        sole=100*r.skin(m,r.sock[s])[scope]
        high=np.min(sole[:,:,1],axis=1)-top
        result[s]=dict(peak_dps=round(speed[k],3),frame=k+1,deg=round(turn[k],3),
                       heel_height_cm=high.round(2).tolist())
    from stride_audit import check
    joints=check(r,m)
    result.update(frames=int(m.n),tracked=len(scope),reversed=sum(int(v['bad']) for v in joints),
                  lateral=sum(int(v['skew']) for v in joints))
    (ROOT/'Saved'/'Checks'/name/'Sill.json').write_text(json.dumps(result,indent=2))
    print(name,len(scope),'pelvis up',result['peak_lift_cm_s'],'cm/s',result['reversed'],result['lateral'],
          *[(s,result[s]['peak_dps'],result[s]['frame'],result[s]['deg']) for s in 'lr'],flush=True)
    return result

if __name__=='__main__':
    for case in sys.argv[1:]:profile(case)
