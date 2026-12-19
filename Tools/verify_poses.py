"""Compare engine positions with GLB source samples in the declared coordinate system."""
import json,sys
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'Tools'))
from inspect_rig import GLB
from render_motion import sample
names=json.loads((ROOT/'Design/import_people.json').read_text())
results=[]
supplement=[pair for key in ('extra_moves','tea_moves','scull_moves','ridge_moves','string_moves','sluice_moves','mill_moves') for pair in json.loads((ROOT/'Design'/(key+'.json')).read_text()).items()]
watchlist=list(json.loads((ROOT/'Design/watch_moves.json').read_text()).items()) if (ROOT/'Design/watch_moves.json').exists() else []
for name,rev in (watchlist if '--watch' in sys.argv else list(names.items())+supplement+watchlist):
    path=ROOT/'QA'/name/rev
    poses=json.loads((path/'evaluated.json').read_text())
    g=GLB(ROOT/'SourceAssets/Characters'/name/'Prepared'/rev/(name+'.glb'))
    indices={n['name']:i for i,n in enumerate(g.doc['nodes'])}
    clips={a['name']:a for a in g.doc['animations']}
    errors=[]
    for move,frames in poses.items():
        for f in frames:
            calc=sample(g,clips[move],f['t'])
            for bone,xyz in f['bones'].items():
                error=float(np.linalg.norm(calc[indices[bone]][:3,3][[0,2,1]]*100-np.array(xyz)))
                errors.append((error,bone,move,round(f['t'],4)))
    maximum=max(errors)
    result={'skin':name,'clips':len(clips),'comparisons':len(errors),'max_cm':maximum[0],'worst':maximum[1:],
            'p95_cm':float(np.percentile([e[0] for e in errors],95)),'pass':maximum[0]<1.0}
    if rev=='Watch01':
        from watch_motion import DX, HALF, PALM
        for hand,start,end,sign in [('r',.642,5.309,1),('l',.742,5.223,-1)]:
            target=np.array([DX,HALF*sign,PALM])*100
            positions=np.array([v['palms'][hand] for v in poses['Roller'] if start<=v['t']<=end])
            offsets=np.linalg.norm(positions-target,axis=1)
            result[hand+'_n']=len(offsets)
            result[hand+'_grip_cm']=float(max(offsets))
            result['pass']=result['pass'] and len(offsets)>=130 and max(offsets)<.5
    if rev=='Sluice01':
        depression=json.loads((ROOT/'SourceAssets/Characters'/name/'Prepared'/rev/'motion.json').read_text())['handle_cm']
        for hand,start,end in [('r',.744,1.825),('l',.582,2.049)]:
            offsets=[]
            for i,snapshot in enumerate(poses['DrawCord']):
                if not start<=snapshot['t']<=end:continue
                wanted=[38,27.5,121.3-depression[i]] if hand=='r' else [35.3,-32.5,103.1]
                offsets.append(float(np.linalg.norm(np.array(snapshot['palms'][hand])-wanted)))
            result[hand+'_n']=len(offsets)
            result[hand+'_grip_cm']=max(offsets)
            result['pass']=result['pass'] and len(offsets)>30 and max(offsets)<1.
    if rev=='Work01':
        work=json.loads((ROOT/'Content/River/Data/Workshop.json').read_text())
        clip=next(iter(poses))
        job=next(row for row in work.values() if row['clip']==clip)
        marks={'Measure':(.183,-.183),'Press':(.158,-.158),'BeatDye':(0.,.147),'Rinse':(0.,.181)}
        assert len(poses[clip])==len(job['frames'])
        for hand,offset in zip('rl',marks[clip]):
            errors=[]
            for row,sample0 in zip(poses[clip],job['frames']):
                target=np.array(sample0[:3])+np.array(sample0[3:6])*(100.*offset)
                errors.append(float(np.linalg.norm(target-np.array(row['palms'][hand]))))
            result[hand+'_n']=len(errors)
            result[hand+'_grip_cm']=max(errors)
            result['pass']=result['pass'] and max(errors)<.4
    result['pass']=bool(result['pass'])
    results.append(result)
    print(result)
    (path/'fidelity.json').write_text(json.dumps(result,indent=2))
if not all(r['pass'] for r in results):sys.exit(1)
