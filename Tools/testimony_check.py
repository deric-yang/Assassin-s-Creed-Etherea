"""Recompute skinned palm versus actual held object in the seven close-ups."""
from testimony import Rig, SIGN, measure, envelope, np, Rotation
import argparse,csv
from pathlib import Path
from collections import defaultdict

def assess(path):
    batches=defaultdict(list)
    with (path/'Sittings.csv').open(encoding='utf8') as f:
        for row in csv.DictReader(f):
            if row['relic']!='None':batches[(row['type'],row['relic'])].append(row)
    assert len(batches)==7, 'Use the SittingsExhibitsLinger check'
    peak=deep=0.
    for (name,item),group in batches.items():
        rig=Rig(name,'Mien')
        print(name,item,len(group))
        for s,d in SIGN.items():
            cloud,*_=measure(rig,s,d)
            results=[]
            for row in group:
                def vec(cols):
                    return [float(row[s+'_'+k]) for k in cols.split()]
                q=Rotation.from_quat(vec('qx qy qz qw'))
                p=q.apply(cloud)+vec('px py pz')
                shift=envelope(item,p)
                values=(shift-p[:,2]) if item=='Coin' else (p[:,0]*d-shift)
                results.append(values.min())
            v=np.array(results)
            assert np.isfinite(v).all()
            print(s,np.round([v.min(),np.median(v),v.max()],3))
            peak=max(peak,v.max())
            deep=min(deep,v.min())
    print('Largest support gap %.3f cm; deepest point %.3f cm'%(peak,-deep))
    assert peak<=.25 and deep>=-.5, 'Check pressure on the hand before shipping'
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('folder',type=Path)
    assess(p.parse_args().folder)
