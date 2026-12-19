"""Compare approximated in-engine palm centres with measured targets in prop space.
The checks cover selected grip frames. They don't measure deformed fingertips.
"""
from pathlib import Path
import math,re,json,argparse
ROOT=Path(__file__).resolve().parents[1]
def check(location):
    samples=[]
    for row in location.read_text(encoding='utf-8',errors='replace').splitlines():
        if 'BIAN tea-grip' not in row:continue
        tag,_,t=row.split('BIAN tea-grip ')[1].split()[:3]
        t=float(t)
        vectors=[]
        for pose in re.findall(r'V\(([^)]*)\)',row.split('BIAN tea-grip ')[1]):
            d=dict(re.findall(r'([XYZ])=([0-9.\-]+)',pose))
            vectors.append([float(d.get(c,0)) for c in 'XYZ'])
        assert len(vectors)==8,(tag,vectors)
        def grip(key,p,centre):
            v=vectors[p]
            samples.append(dict(shot=tag,t=t,part=key,xyz=v,cm=round(math.dist(v,centre),3)))
        grip('lid',3,[-1.3,-1.8,22.3])
        grip('ear',4,[-13.5,3.1,12.2])
        if 6.16<t<9.26:grip('rim',6,[-4.9,-6.2,3.1])
        if 7.19<t<8.15:grip('foot',7,[.9,4.8,-.9])
    return samples
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('probe')
    p.add_argument('--game')
    a=p.parse_args()
    out=ROOT/'QA'
    if a.game:
        out=out/'Standalone'/a.game
        log=out/(a.probe+'.log')
        folder=out/'Saved'/'Checks'/a.probe
    else:
        log=out/('play_'+a.probe+'.log')
        folder=ROOT/'Saved'/'Checks'/a.probe
    report=json.loads((folder/'report.json').read_text())
    assert report['tea']==1 and report['pourFrames']>=30 and report['sipFrames']>=15
    data=check(log)
    assert len(data)>=25 and set(s['part'] for s in data)=={'lid','ear','rim','foot'}
    results=dict(probe=a.probe,frames=report['pourFrames'],samples=len(data),
        maximum_cm=max(s['cm'] for s in data),points=data)
    (out/('contacts_'+a.probe+'.json')).write_text(json.dumps(results,indent=1))
    print(a.probe,len(data),'samples. Worst',max(data,key=lambda s:s['cm']))
    assert results['maximum_cm']<2.35
