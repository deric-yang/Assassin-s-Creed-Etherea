"""Footprint audit on the four flat household lanes. Measure from the
visible skin instead of assuming a root or ankle is a planted foot.
Distance here is relative to each mesh datum, 9 mm above the pavement.
"""
from stride_replay import *
from kin_clasp import PAIRS
import sys,csv

def roll(case):
    i='ABCD'.index(case[5])
    folder=ROOT/'Saved/Checks'/case
    with (folder/'Partners.csv').open(encoding='utf-8-sig') as f:rows=list(csv.DictReader(f))
    results=[]
    for j,name in enumerate(PAIRS[i][:2]):
        who=223+i*2+j
        r,m=replay(case,who,name,version='Clasp')
        assert np.array_equal(m.frame,np.array([int(a['frame']) for a in rows]))
        pace=np.array([float(x['pace'+str(j)]) for x in rows])
        turn=np.array([float(x['yaw'+str(j)]) for x in rows])
        st=list(stance(r,m,np.full(m.n,.009)))
        air=np.minimum(st[0].lo,st[1].lo)*100.
        gaps=air>2.
        walk=(pace>8)&(pace<158.)
        drift=[]
        for foot in st:
            u=foot.down
            for z in np.where(u)[0]:
                dt=m.dt[z+1]
                dist=foot.dx[z]*100.
                drift.append(dict(i=int(z+1),side=foot.side,t=round(m.time[z+1],4),angle=round((turn[z+1]-turn[z]+180)%360-180,2),
                   speed=round(pace[z+1],2),dx=round(dist,4),velocity=round(dist/dt,2),at=m.labels[z],to=m.labels[z+1],
                   early=round(foot.lo[z]*100.,3),late=round(foot.lo[z+1]*100.,3),blend=round(m.blend[z+1],3)))
        drift.sort(key=lambda q:-q['dx'])
        dist=np.array([p['dx'] for p in drift])
        free=np.array([p['velocity'] for p in drift])
        flight=[]
        for z in np.flatnonzero(gaps&np.r_[True,~gaps[:-1]]):
            clean=np.flatnonzero(~gaps[z:])
            tail=z+clean[0] if len(clean) else len(gaps)-1
            flight.append(dict(at=round(m.time[z],4),label=m.labels[z],seconds=round(m.time[tail]-m.time[z],4),worst=round(air[z:tail+1].max(),3)))
        flight.sort(key=lambda q:-q['seconds'])
        gap=round(max([p['seconds'] for p in flight]+[0.]),3)
        longest=int((walk&gaps).sum())
        data=dict(who=who,name=name,samples=m.n,contacts=len(drift),height_cm=np.round(np.percentile(air,[0,50,90,99,100]),3).tolist(),
                  peak_gap=gap,suspended_walk=longest,walking=int(walk.sum()),sum_cm=round(dist.sum(),2),
                  mean=round(dist.mean(),4),over_1cm=int((dist>1).sum()),velocity=np.round(np.percentile(free,[50,95,99,100]),3).tolist(),
                  distances=np.round(np.percentile(dist,[50,90,95,99,100]),3).tolist(),worst=drift[:15],gaps=flight[:7])
        results.append(data)
        print(who,name,len(drift),'susp',f'{longest}/{int(walk.sum())}',gap,'height',data['height_cm'][0],
            'dx',data['distances'][2:],'>1',data['over_1cm'],'sum',data['sum_cm'],drift[0]['t'],drift[0]['to'],flush=True)
    (folder/'Soles.json').write_text(json.dumps(results,indent=2))
    return results
if __name__=='__main__':
    for case in sys.argv[1:]:roll(case)
