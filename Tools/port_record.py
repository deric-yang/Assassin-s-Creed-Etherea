"""Audit one installed game and its opt-in, sandboxed route recordings.

No UE save data, input events, project paths or raw traces leave QA. Only
compact summaries, executable checksums and per-route numbers are copied
beside a build on an explicit --publish and a clean review.
"""
import argparse,csv,hashlib,json,re
from collections import defaultdict
from pathlib import Path
from kin_plan import CHILDREN
from stride_replay import ROOT,check,replay,np,inv,rv,mag

def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))

def hashfile(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def write(path,data):
    path.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n',encoding='utf8')

def tracks(folder,residents):
    sample=folder/'Skeleton.csv'
    if not sample.exists():return []
    by_id=defaultdict(list)
    with sample.open(encoding='utf-8-sig') as f:
        for d in csv.DictReader(f):by_id[int(d['id'])].append(d)
    assert len(by_id),folder
    result=[]
    for ident,rows in sorted(by_id.items()):
        npc=residents.get(ident) if ident else None
        assert ident==0 or npc,ident
        name=npc['skin'] if ident else 'FerryRunner'
        version='SmallFlow' if ident in CHILDREN else ('Flow' if int(rows[0]['flow']) else None)
        r,m=replay(folder.name,ident,name,version=version,samples=rows)
        if npc:
            # Scale is per resident, on the skinned component. Remove
            # that last scale to compare against the correct bind pose.
            scale=np.array([npc['width'],npc['height'],npc['width']])
            for k in m.P:m.P[k]/=scale
        metrics=check(r,m)
        error=max(float(mag(m.P[k]-m.P[p]-m.Q[p]@r.delta[k]).max()*100)
                  for k,p in r.par.items() if k in m.P and p and k!='pelvis')
        # Keep the raw peak, and separately measure continuous motion.
        # An explicit reset changes position by hundreds of metres.
        # Skipped capture ticks also do not represent a single-frame turn.
        cut=(mag(np.diff(m.P['pelvis'],axis=0))>1.5)|(np.diff(m.frame)!=1)
        worst={};flow={}
        for key in r.names:
            par=r.par.get(key)
            if key=='pelvis' or not par or m.n<2:continue
            local=inv(m.Q[par])@m.Q[key]
            angle=np.rad2deg(mag(rv(inv(local[:-1])@local[1:])))
            rate=angle/np.maximum(m.dt[1:],.00001)
            for out,value in ((worst,rate),(flow,np.where(cut,-1.,rate))):
                j=int(value.argmax())
                if value[j]>out.get('rate',-1):
                    out.update(rate=float(rate[j]),degrees=round(float(angle[j]),3),joint=key,at=round(float(m.time[j+1]),5),
                        cut=bool(cut[j]),actor=ident,before=str(m.labels[j]),after=str(m.labels[j+1]))
        result.append(dict(actor=ident,rig=name,frames=m.n,longest=round(error,5),reversed=sum(t['bad'] for t in metrics),
            lateral=sum(t['skew'] for t in metrics),peak=worst,continuous=flow,cuts=int(cut.sum()),flex=round(float(max(t['high'] for t in metrics)),3),
            details=metrics))
    return result

def record(folder,people,update):
    rep=read(folder/'report.json')
    assert rep['case']==folder.name,folder
    previous=folder/'Review.json'
    file=folder/'Skeleton.csv'
    tag=hashfile(file) if file.is_file() else None
    old=read(previous) if previous.is_file() and not update else {}
    if tag and old.get('hash')==tag and old.get('script')==SCRIPT:
        poses=old['poses']
    else:
        poses=tracks(folder,people)
        if poses:write(previous,dict(hash=tag,script=SCRIPT,poses=poses))
    photos=len(list(folder.glob('*.png')))
    worst=max((a['peak'] for a in poses),key=lambda a:a.get('rate',0.),default={})
    flow=max((a['continuous'] for a in poses),key=lambda a:a.get('rate',0.),default={})
    assert not worst or np.isfinite(worst['rate'])
    # Stronger than a count over the 3.75 degree diagnostic threshold.
    # Include even the most nearly straight elbow or knee during a blend.
    bends=[a for p in poses for a in p['details']]
    extension=min((a['low'] for a in bends),default=None)
    if extension is not None:
        assert np.isfinite(extension),folder
    return dict(probe=folder.name,passed=int(rep['pass']),graphics=int(not rep['null_rhi']),resets=rep['resets'],
        residents=rep['residents'],moves=rep['player_moves'],metres=round(rep.get('metres',0.),3),seconds=round(rep['seconds'],4),
        marks=rep.get('marks',0),frames=photos,requested=rep['png_jobs'],saved=rep['png_saved'],
        actors=len(poses),joints=sum(4*p['frames'] for p in poses),reversed=sum(p['reversed'] for p in poses),
        lateral=sum(p['lateral'] for p in poses),length_cm=max((p['longest'] for p in poses),default=0.),
        fastest_dps=round(worst.get('rate',0.)),bone=worst.get('joint',''),clip=worst.get('after',''),at=worst.get('at',''),
        peak_at_cut=int(worst.get('cut',False)),cuts=sum(p['cuts'] for p in poses),
        continuous_dps=round(flow.get('rate',0.)),joint=flow.get('joint',''),actor=flow.get('actor',''),motion=flow.get('after',''),
        time=flow.get('at',''),minimum_deg=round(extension,5) if bends else None,
        maximum_deg=round(max(x['high'] for x in bends),5) if bends else None,
        any_negative=int(any(x['low']<0 for x in bends)))

SCRIPT=hashfile(Path(__file__))
def main():
    arg=argparse.ArgumentParser()
    arg.add_argument('build')
    arg.add_argument('--only',default='.*',help='Full regular expression matching a set of checks')
    arg.add_argument('--fresh',action='store_true')
    arg.add_argument('--publish',action='store_true')
    a=arg.parse_args()
    assert re.fullmatch('[A-Za-z0-9_-]+',a.build)
    base=ROOT/'QA/Standalone'/a.build
    game=ROOT/'Distribution'/a.build
    people={int(x['id'][1:]):x for x in read(ROOT/'Content/River/Data/Riverfolk.json')['residents']}
    rows=[]
    for f in sorted((base/'Saved/Checks').glob('*/report.json')):
        if not re.fullmatch(a.only,f.parent.name):continue
        r=record(f.parent,people,a.fresh);rows.append(r)
        print(r['probe'],r['passed'],r['joints'],r['reversed'],r['lateral'],r['length_cm'],r['fastest_dps'],r['bone'],r['clip'],flush=True)
    assert rows,'no completed runs'
    total=lambda k:sum(d[k] for d in rows)
    bad=[d['probe'] for d in rows if not d['passed'] or not d['graphics'] or d['reversed'] or d['lateral'] or d['any_negative'] or
        d['length_cm']>.3 or not d['frames']>=d['saved']==d['requested'] or d['residents']!=len(people)]
    manifest=dict(manifest=a.build,probes=len(rows),marks=total('marks'),distance=round(total('metres'),3),duration=round(total('seconds'),3),
        recorded=total('saved'),resets=total('resets'),routes_with_bones=sum(d['joints']>0 for d in rows),
        signed_samples=total('joints'),reverse=total('reversed'),off_plane=total('lateral'),review=bad,
        signed_min_deg=min((d['minimum_deg'] for d in rows if d['joints']),default=None),
        flexion_max_deg=max((d['maximum_deg'] for d in rows if d['joints']),default=None),
        runs_with_negative=total('any_negative'),
        thresholds=dict(bend_deg=3.75,minimum_signed_bend_deg=0.,off_plane_deg=15.,off_plane_min_bend_deg=5.,bone_length_error_cm=.3),
        executables={s:hashfile(game/'Windows'/s) for s in ['Bianjing.exe','Bianjing/Binaries/Win64/Bianjing.exe']})
    print(manifest)
    dest=base/'Review' if not a.publish else game
    if a.publish:assert not bad and all(d['moves']>=54 for d in rows)
    dest.mkdir(parents=True,exist_ok=True)
    with (dest/'Routes.csv').open('w',encoding='utf8',newline='') as f:
        out=csv.DictWriter(f,fieldnames=list(rows[0]));out.writeheader();out.writerows(rows)
    write(dest/'Checks.json',manifest)
    if bad:raise SystemExit(1)
if __name__=='__main__':main()
