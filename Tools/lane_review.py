"""Check the UE tracks on the market performers, including pickups and exits."""
from kin_review import *
import csv
def inspect(case):
    out=ROOT/'Saved/Checks'/case
    report=json.loads((out/'report.json').read_text(encoding='utf-8-sig'))
    with (out/'Skeleton.csv').open(encoding='utf-8-sig') as f:
        ids=sorted(set(int(q['id']) for q in csv.DictReader(f)))
    band={217:'Runner',218:'Traveller',219:'Woodworker',220:'Musician'}
    bodies=[view(case,i,band.get(i)) for i in ids]
    roster={0,*range(231,235)} if case.startswith('yard') else {0}
    if any(tag in case for tag in ('Study','Walk','Listen')):roster.discard(0)
    if case.startswith('halcyon'):roster={0,*band}
    if 'Pool' in case or 'Press' in case or 'Strings' in case:roster={0}
    if 'School' in case:roster={237,238,239,240} if 'Study' in case else {0,237,238,239,240}
    hinges=sum(4*t['frames'] for t in bodies)
    ok=roster.issubset(set(ids)) and all(
        data['frames']>24 and data['bad']==0 and data['lateral']==0 and data['fk_cm']<.3 for data in bodies)
    evidence=dict(case=case,ids=ids,route_pass=bool(report['pass']),joints_pass=ok,limbs=hinges,bodies=bodies,
        stage={k:r for k,r in report.items() if k.startswith(('lion_','wheel_','finger_','game_','pool_','print_','string_','swing_','amber_','azure_'))})
    (out/'Guard.json').write_text(json.dumps(evidence,indent=2))
    print(case,'joints',ok,hinges,'route',report['pass'],flush=True)
    return evidence
if __name__=='__main__':
    d=[inspect(case) for case in sys.argv[1:]]
    print(sum(q['limbs'] for q in d),'samples total')
    if not all(q['joints_pass'] and q['route_pass'] for q in d):raise SystemExit(1)
