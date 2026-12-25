"""Check the three witnesses, including their contacts at each story reveal."""
from testimony import Rig, SIGN, measure, envelope, np, Rotation
import argparse,csv
from pathlib import Path
from collections import defaultdict

def marks(rows):
    """Use the left socket actually evaluated by the renderer, not the IK goal."""
    from scipy.spatial import cKDTree
    assert {r['page']for r in rows}=={'saved','remember','cable'}
    assert all((r['page']=='cable')==(r['relic']=='DoubleMark') for r in rows)
    def values(column):return np.asarray([float(r[column]) for r in rows])
    for name in ('marks_offset','marks_roll','l_camera','l_wrist','r_wrist','pad_cm'):
        v=values(name)
        assert np.isfinite(v).all()
        print(name,np.round([v.min(),np.median(v),v.max()],4))
    assert values('marks_offset').max()<.012 and values('marks_roll').max()<.1
    assert values('pad_cm').max()<.2
    assert max(values('l_wrist').max(),values('r_wrist').max())<=45.
    rig=Rig("Cantor",'Mien')
    left=measure(rig,'l',1)[0]
    right=measure(rig,'r',-1)[0]
    surface=cKDTree(left)
    faces={}
    for page in ['saved','remember','cable']:
        section=[r for r in rows if r['page']==page]
        assert len(section)>=48
        faces[page]=np.array([float(r['l_camera']) for r in section])
        separation=[]
        support=[]
        for r in section[::11]:
            # Measure the gap between both skinned hands at regular intervals.
            parts=[float(r['r_'+k]) for k in 'px py pz qx qy qz qw'.split()]
            cloud=Rotation.from_quat(parts[3:]).apply(right[::11])+parts[:3]
            gap=surface.query(cloud,distance_upper_bound=20)[0].min()
            separation.append(gap)
            # During the rollover his right hand yields to the left.
            if page!='cable' or float(r['t'])>2.25:support.append(gap)
        assert support and max(support)<.26, 'Floating support hand'
        if page=='cable':
            assert faces[page][0]<.061 and min(faces[page][-21:])>.36
            assert np.max(np.abs(np.diff(faces[page])))<.17, 'Check for an abrupt wrist flip'
            assert 2.<max(separation)<12., 'The fingers need room to change places'
        else:assert faces[page].max()<.0, 'Wait for the question before opening his palm'
        print(page,'facing',np.round([faces[page].min(),faces[page].max()],3),
              'sampled support distance',np.round([min(separation),max(separation)],3))
    assert faces['cable'].mean()>max(faces[k].mean()for k in ('saved','remember'))+.21

def assess(path,clay=False):
    batches=defaultdict(list)
    palm=[]
    with (path/'Sittings.csv').open(encoding='utf-8-sig') as f:
        for row in csv.DictReader(f):
            if row['relic'] in ('DoubleMark','PalmMark'):
                palm.append(row)
            elif row['relic']!='None':
                batches[(row['type'],row['relic'])].append(row)
    names={'TabletProof','LacquerSeal','Filament','Roll'}
    if not clay:names.update({'CricketFlask','StageGong','TableMirror','Coin','CallingCard','PromptBook'})
    assert {i for who,i in batches}==names and len(batches)==len(names), 'Use the SittingsExhibitsLinger check'
    marks(palm)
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
    p.add_argument('--clay',action='store_true',help='SittingsExhibitsOnlyClayLinger')
    args=p.parse_args()
    assess(args.folder,args.clay)
