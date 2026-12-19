"""On-engine playback at actual blends, not the individual baked animations.
Separate paired distance (Partners.csv) from anatomy (Skeleton.csv).
"""
from stride_replay import replay,check,mag,rv,inv,ROOT,np
from kin_clasp import PAIRS
from kin_plan import CAST,CHILDREN
import json,sys
def view(case,who,name=None):
    if name is None:name=CAST[who-223][0] if who else 'FerryRunner'
    r,m=replay(case,who,name,version='SmallFlow' if who in CHILDREN else 'Flow')
    data=check(r,m)
    changes=np.where(m.labels[1:]!=m.labels[:-1])[0]+1
    snaps=[]
    for k in r.names:
        if k=='pelvis' or not r.par[k]:continue
        local=inv(m.Q[r.par[k]])@m.Q[k]
        turn=np.rad2deg(mag(rv(inv(local[1:])@local[:-1])))
        j=int(np.argmax(turn/m.dt[1:]))
        snaps.append(dict(bone=k,degrees=round(turn[j],3),speed=round(turn[j]/m.dt[j+1]),
            first=m.labels[j],second=m.labels[j+1],time=m.time[j+1]))
    snaps.sort(key=lambda x:-x['speed'])
    record=dict(name=name,who=who,frames=m.n,seconds=round(m.t,3),limbs=data,changes=len(changes),worst=snaps[:8],
        bad=sum(d['bad'] for d in data),lateral=sum(d['skew'] for d in data),
        maximum_deg=max(d['high'] for d in data),max_wrist_deg=max(d['tip'] for d in data if d['limb']=='arm'),
        fk_cm=round(m.residual.max()*100,4),clips={k:int(np.sum(m.labels==k)) for k in np.unique(m.labels)})
    a=snaps[0]
    print(name,record['frames'],'bad',record['bad'],'side',record['lateral'],'peak',round(record['maximum_deg'],2),
          'wrist',round(record['max_wrist_deg'],2),'FK',record['fk_cm'],'speed',a['bone'],a['speed'],a['second'],a['time'])
    return record
def review(case):
    j=ord(case[5])-65
    source=ROOT/'Saved/Checks'/case
    p=json.loads((source/'report.json').read_text(encoding='utf-8-sig'))
    print(case,p['pass'],p['kin_samples'],'held cm',round(p['kin_max_cm'],4))
    data=[view(case,223+2*j+i) for i in (0,1)]
    checked=sum(4*a['frames'] for a in data)
    result=dict(route=case,poses=data,hinges=checked,contact=p['kin_samples'],residual=p['kin_max_cm'],route_pass=p['pass'])
    result['joints_pass']=all(v['bad']==0 and v['lateral']==0 and v['fk_cm']<.3 for v in data)
    (source/'Knuckles.json').write_text(json.dumps(result,indent=2))
    return result
if __name__=='__main__':
    print(sum(review(name)['hinges'] for name in sys.argv[1:]),'hinges')
