"""Audit final in-game forearms and knees during courtyard interactions."""
import argparse
import csv
import json
from pathlib import Path
import numpy as np
from stride_replay import replay, ROOT, R, SIGN
from stride_audit import measure, Note, inv


def readings(folder, case):
    result = json.loads((folder/case/'report.json').read_text(encoding='utf-8-sig'))
    if not result['pass']:
        raise ValueError('Traversal probe failed')
    with (folder/case/'Skeleton.csv').open(encoding='utf-8-sig') as f:
        data = [x for x in csv.DictReader(f) if int(x['id']) == 0]
    rig, motion = replay(case, 0, 'NightHeron', version='Flow', samples=data)
    spans = []
    seq = np.where(motion.mode == 24)[0]
    for ix in np.split(seq, np.where(np.diff(seq) > 1)[0]+1):
        if len(ix) < 5:
            continue
        pose = Note(P={k:v[ix] for k,v in motion.P.items()},
                    Q={k:v[ix] for k,v in motion.Q.items()}, n=len(ix))
        # Neighbouring test stations are approached independently. Do not
        # mix the transition from the preceding station into this sample.
        item = {'time':round(motion.time[ix[0]], 3), 'n':pose.n}
        for side in SIGN:
            arm = measure(rig, pose, side, True)
            leg = measure(rig, pose, side, False)
            q = [pose.Q[f'{bone}_{side}'] for bone in ('upperarm','lowerarm','hand')]
            delta = np.stack([R.from_matrix(inv(w[:-1])@w[1:]).magnitude() for w in q])
            step = np.rad2deg(delta.max(0))
            # The bone capture reports world-space orientations once
            # per game tick. Normalise by the sampling interval.
            interval = np.diff(motion.time[ix])
            if np.any(interval <= 0):
                raise ValueError("Non-monotone skeleton time")
            item[side] = dict(reversed=arm['bad'], skew=arm['skew'], knee=leg['bad'],
                              peak_deg_s=round(float((step/interval).max()), 1),
                              bend=round(arm['high'], 2), wrist=round(arm['tip'], 2),
                              peak=round(float(step.max()), 2),
                              peakAt=round(float(motion.time[ix[1+step.argmax()]]-motion.time[ix[0]]), 3))
        spans.append(item)
    if not spans or len(spans) != result["visits"]:
        raise ValueError(f'Incomplete data: {len(spans)} of {result["visits"]} stations')
    return spans, result


if __name__ == '__main__':
    cmd = argparse.ArgumentParser()
    cmd.add_argument('case')
    cmd.add_argument('--installed')
    cmd.add_argument('--details',action='store_true')
    cmd.add_argument('--check',action='store_true')
    args = cmd.parse_args()
    root = ROOT/'QA'/'Standalone'/args.installed if args.installed else ROOT
    rows, metrics = readings(root/'Saved'/'Checks', args.case)
    items = [r[s] for r in rows for s in SIGN]
    summary = {k:sum(d[k] for d in items) for k in ['reversed','skew','knee']}
    summary.update({k:max(d[k] for d in items) for k in ['bend','wrist','peak','peak_deg_s']})
    print(args.case, len(rows), 'visits', sum(r['n'] for r in rows), 'frames', summary)
    if args.details:
        for n, data in enumerate(rows):
            print(n, json.dumps(data))
    if args.check:
        if any(summary[k] for k in ('reversed','skew','knee')) or metrics.get('wrong_palm',0):
            raise ValueError('Inspect anatomically suspect frames')
        if summary['peak_deg_s']>865.:
            raise ValueError('Inspect discontinuous elbow or wrist motion')
        if max((v for k,v in metrics.items() if k.endswith('_cm') and k[:-3]+'_pairs' in metrics), default=0)>1.5:
            raise ValueError('Check glass, lot, incense or bell hand contacts')
