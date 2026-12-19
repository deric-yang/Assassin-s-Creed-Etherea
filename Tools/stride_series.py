"""Review locomotion from matched input routes. Exit on mechanical
failures. Speeds and the short load-bearing segments are review items,
not a subjective motion acceptance test. All distances in centimetres.
"""
import argparse,csv,json,re
from stride_balance import audit,OUT
from stride_tack import ROOT,screen
from stride_clearance import cross

CASES="""TackSlowPeak:30 ShufflePeak:60 TackPeak:60 TackHitchPeak:60 TackJogPeak:48 TackMirrorRushPeak:48 TackSlowMirrorWing:60 TackMirrorWing:24 TackSlowWing:48 TackJogWing:30 TackRushWing:27 ShuffleWing:24 TackMirrorSlowHitchWing:60 TackSlowHitchWing:60""".split()


def collect(keys,group,installed=None,measure=False):
    rows=[]
    checks=ROOT/'QA'/'Standalone'/installed/'Saved'/'Checks' if installed else ROOT/'Saved'/'Checks'
    for key in keys:
        if not re.fullmatch('stride[A-Za-z0-9_]+',key):
            raise ValueError(key)
        folder=checks/key
        trace=folder/'Skeleton.csv'
        run=folder/'report.json'
        status=json.loads(run.read_text(encoding='utf-8-sig'))
        assert status['pass'] and not status['resets'],key
        if measure:
            screen(key,False,folder)
            cross(key,folder=folder)
        ledger=OUT/(key+'Overlap.csv')
        for f in (ledger,OUT/(key+'.npz'),OUT/(key+'.json')):
            if f.stat().st_mtime<trace.stat().st_mtime:
                raise RuntimeError('Stale measurement. Use --measure to update '+str(f))
        with ledger.open() as f:
            hits=list(csv.DictReader(f))
        results=json.loads((OUT/(key+'.json')).read_text())
        a=audit(key,False)
        rows.append(dict(case=key,frames=a['frames'],overlap=len(hits),below177=a['samples_below_177'],
                         unsupported=a['above_15mm'],bad=a['signed_fail'],signed=sum(x['n'] for x in results['tests']),
                         min_angle=round(a['min_deg'],3),lowest=round(a['lowest_cm'],3),drift=round(a['drift_cm'][0][0],4),
                         dps=round(a['peak'][0],1),limb=a['peak'][1],second=round(a['peak'][2],4),
                         swing=round(a['peak_swing_cm_s'][0],1),pelvis=round(a['peak_pelvis_cm_s'][0],1),
                         short=len(a['brief']),switches=len(a['switches'])))
    if not rows:raise ValueError("No matching cases")
    count={s:sum(x[s] for x in rows) for s in ['frames','overlap','below177','unsupported','bad','signed','short','switches']}
    count.update({s:min(x[s] for x in rows) for s in ['min_angle','lowest']})
    count.update({s:max(x[s] for x in rows) for s in ['dps','drift','swing','pelvis']})
    data=dict(totals=count,rows=rows,source=installed or 'editor')
    (OUT/('Series'+group+'.json')).write_text(json.dumps(data,indent=2),encoding='utf-8')
    print(group,len(rows),count,flush=True)
    return data


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('tag')
    p.add_argument('--installed')
    p.add_argument('--measure',action='store_true',help="Regenerate the source measurements, including mesh intersection tests")
    p.add_argument('--list',action='store_true')
    p.add_argument('--keys',nargs='+')
    args=p.parse_args()
    if not re.fullmatch('[A-Za-z0-9_]+',args.tag):raise ValueError(args.tag)
    if args.list:
        for case in CASES:print('stride'+case.replace(':',args.tag+':'))
    else:
        keys=args.keys or ['stride'+case.split(':')[0]+args.tag for case in CASES]
        report=collect(keys,args.tag,args.installed,args.measure)['totals']
        if report['overlap'] or report['bad'] or report['unsupported'] or report['lowest']<-.2:
            raise SystemExit(1)
