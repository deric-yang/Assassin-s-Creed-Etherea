"""Review native, unscaled game-thread stamps. No synthetic times in performance reports.
Run with an archive name and one or more existing -RiverTiming probe identifiers.
"""
import argparse,csv,json,re
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]

def quantile(data,q):
    a=sorted(data)
    return round(a[min(len(a)-1,int(len(a)*q))],3) if a else None

def summarize(rows,k):
    a=[float(row[k]) for row in rows]
    return dict(frames=len(a),ms=sum(a),p50=quantile(a,.50),p95=quantile(a,.95),p99=quantile(a,.99),
                max=quantile(a,1),over33=sum(t>100/3 for t in a),over50=sum(t>50 for t in a),
                over100=sum(t>100 for t in a),above100ms=sum(max(t-100,0) for t in a))

def entrance(rows, first_input):
    """Report the first fully visible street frame separately from scripted input.

    Rows start after engine startup. Use only a real title to street
    transition. A skipped title is different from a zero-second title.
    """
    if rows[0]['title'] != '1':
        return None
    released = next((n for n, row in enumerate(rows) if row['title'] == '0'), None)
    if released is None or released > first_input:
        raise ValueError('No street frame before the start of this walk')
    street = rows[released]
    clock = float(street['clock'])
    return dict(first_street_clock=clock,
                wait_before_input_s=round(float(rows[first_input]['clock']) - clock, 6),
                waiting_frames=first_input-released,
                pending_on_street=int(street['pending']))

def check(archive,case):
    folder=ROOT/'QA/Standalone'/archive/'Saved/Checks'/case
    report=json.loads((folder/'report.json').read_text(encoding='utf-8-sig'))
    assert report['pass'] and not report['fixed_time_step'] and not report['null_rhi']
    assert report['case']==case
    with (folder/'FrameTimes.csv').open(encoding='utf-8-sig',newline='') as f:
        r=list(csv.DictReader(f))
    assert r and len(r)==report['timing_rows'] and report['active_from']>0
    assert all(int(a['row'])==n+1 for n,a in enumerate(r))
    assert all(abs((float(b['clock'])-float(a['clock']))*1000-float(b['real_ms']))<.003 for a,b in zip(r,r[1:]))
    start=report['active_from']-1
    assert start<len(r)
    street=entrance(r,start)
    active=r[start:]
    # Routes can conclude part way through a tick. Require the evaluated duration list itself.
    assert abs(len(active)-report['timed_frames'])<=1,(len(active),report['timed_frames'])
    active=active[:report['timed_frames']]
    assert len(active)==report['timed_frames']
    stamps=summarize(active,'game_ms')
    for k in ('max','p50','p95','p99'):
        assert abs(stamps[k]-report[k+'_ms'])<.002,(k,stamps[k],report[k+'_ms'])
    groups={'ready':active,
            'first_five':[i for i in active if float(i['route_s'])<5],
            'subsequent':[i for i in active if float(i['route_s'])>=5],
            'near_screenshot':[i for i in active if 1<=int(i['age'])<=4],
            'outside_screenshots':[i for i in active if not 1<=int(i['age'])<=4],
            'pending':[i for i in active if int(i['pending'])],
            'complete':[i for i in active if not int(i['pending'])],
            'title':[i for i in r[1:] if i['title']=='1']}
    log=(folder.parents[2]/(case+'.log')).read_text(encoding='utf-8-sig',errors='ignore')
    waits=[i for i in log.splitlines() if 'Waited for PSO creation' in i or 'BIAN title unlock' in i]
    largest=sorted(active,key=lambda x:float(x['real_ms']),reverse=True)[:12]
    return dict(case=case,archive=archive,units='Positions in centimetres, rotation and fov in degrees, timings in ms unless _s or clock',
                marks=report['marks'],movements=report['metres'],precompile_at_start=int(active[0]['pending']),
                shot_count=report['png_jobs'],title=report['title_frames'],ready_clock=float(active[0]['clock']),
                title_pipeline_peak=report['title_pipeline_peak'],title_pipeline_release=report['title_pipeline_release'],
                game=stamps,wall={k:summarize(v,'real_ms') for k,v in groups.items()},slowest=largest,
                startup_evidence=waits[:20],entrance=street)

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('archive')
    ap.add_argument('routes',nargs='+')
    args=ap.parse_args()
    for name in (args.archive,*args.routes):assert re.fullmatch(r'[A-Za-z0-9_-]+',name)
    for case in args.routes:
        data=check(args.archive,case)
        m=data['wall']['ready']
        worst=data['slowest'][0]
        entry=data['entrance']
        if entry is not None:
            print(case, 'street clock', entry['first_street_clock'],
                  's before scripted input', entry['wait_before_input_s'],
                  'pending when title cleared', entry['pending_on_street'])
        print(case,'wall',m['frames'],'p50',m['p50'],'p95',m['p95'],'p99',m['p99'],
              'max',m['max'],'at',worst['route_s'],'s','mark',worst['mark'],'mode',worst['mode'],
              'PSOs',worst['pending'],'prev_plate',worst['plate'],'age',worst['age'],
              'pending at first input',data['precompile_at_start'],'over100',m['over100'])
        (ROOT/'QA/Standalone'/args.archive/'Saved/Checks'/case/'Pace.json').write_text(
                json.dumps(data,indent=2,ensure_ascii=False),encoding='utf-8')
if __name__=='__main__':
    main()
