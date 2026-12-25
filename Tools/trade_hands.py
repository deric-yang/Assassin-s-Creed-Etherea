"""Check the arms on the actual market residents, against their recorded speech.

Run with the folder produced by Tools/boatwalk.ps1 -Include TradeTalk.
No audio or images are synthesized here. All distances are in cm.
"""
import argparse
import csv
import math
from collections import defaultdict
from pathlib import Path


def minus(a, b):
    return tuple(x-y for x, y in zip(a, b))


def dot(a, b):
    return sum(x*y for x, y in zip(a, b))


def length(a):
    return math.sqrt(dot(a, a))


def unit(a):
    d=length(a)
    if d<.00001:
        raise ValueError("Zero-length limb or elbow plane")
    return tuple(x/d for x in a)


def normal(a, axis):
    return unit(minus(a, (dot(axis,a)*t for t in axis)))


def angle(a, b):
    return math.degrees(math.acos(min(1.,max(-1.,dot(unit(a),unit(b))))))


def check(path, strict=False):
    data=defaultdict(lambda:[[],[]])
    with (path/'VoiceHands.csv').open(encoding='utf-8-sig',newline='') as stream:
        for raw in csv.DictReader(stream):
            r={k:float(v) for k,v in raw.items()}
            if not all(math.isfinite(v) for v in r.values()):
                raise ValueError("Nonfinite component")
            i=int(r['hand'])
            def vec(k):
                return tuple(r[k+x] for x in 'xyz')
            for k in 'tsewpqv':
                r[k]=vec(k)
            a,b=minus(r['e'],r['s']),minus(r['w'],r['e'])
            aim=unit(minus(r['w'],r['s']))
            r['elbow']=angle(a,b)
            r['upper'],r['lower']=length(a),length(b)
            r['plane']=normal(a,aim)
            r['bind']=dot(r['plane'],normal(r['t'],aim))
            r['outside']=dot(r['plane'],normal((.53*(1.-2*i),-.66,-.8),aim))
            data[int(r['id'])][i].append(r)
    result={}
    for who,hands in sorted(data.items()):
        left,right=hands
        if not left or len(left)!=len(right) or any(a['frame']!=b['frame'] for a,b in zip(left,right)):
            raise ValueError(f"Missing pair B{who}")
        rows=[r for x in hands for r in x if r['weight']>.97]
        if not rows:
            raise ValueError(f"Unmeasured line B{who}")
        steps=[(a,b) for h in hands for a,b in zip(h,h[1:]) if a['weight']>.1 and b['weight']>.1 and b['frame']==a['frame']+1]
        pairs=[(a,b) for a,b in zip(left,right) if a['weight']>.97]
        widths=[a['p'][0]-b['p'][0] for a,b in pairs]
        def at(t):
            return min(pairs,key=lambda p:abs(p[0]['time']-t))
        spread=lambda t:round(length(minus(at(t)[0]['p'],at(t)[1]['p'])),2)
        drift=max(max(r[k] for r in h)-min(r[k] for r in h) for h in hands for k in ('upper','lower'))
        limits=[min(r[k] for r in rows) for k in ('bind','outside','elbow')]
        upper=[max(r[k] for r in rows) for k in ('elbow','bend')]
        worst,max_roll=min(dot(a['plane'],b['plane']) for a,b in steps),max(angle(a['q'],b['q']) for a,b in steps)
        measure=dict(n=len(rows),bind=limits[0],pole=limits[1],low=limits[2],bend=upper[0],wrist=upper[1],
                     plane=worst,turn=max_roll,drift=drift,side=min(widths),
                     gap=min(length(minus(a['p'],b['p'])) for a,b in pairs))
        if who==243:
            measure.update(wide=spread(1.88),thin=spread(2.85))
        if who==266:
            measure.update(stop=at(1.46)[1]['q'][1])
        result[who]={k:round(v,3) for k,v in measure.items()}
        if strict:
            def need(condition):
                if not condition:
                    raise ValueError(f"Review B{who}: {result[who]}")
            need(len(rows)>=44 and left[0]['time']<.14 and left[-1]['time']>=2.65)
            need(5.<limits[2] and upper[0]<153. and upper[1]<45. and drift<.5)
            need(limits[0]>.60 and limits[1]>.15 and worst>.2 and max_roll<61.)
            need(measure['side']>1. and measure['gap']>6.)
            if who==243:
                need(measure['wide']>measure['thin']+24 and measure['thin']<25)
            if who==266:
                need(measure['stop']>.32)
    if strict and sorted(result)!=list(range(241,269)):
        raise ValueError("Expected every voice from B241 through B268")
    return result


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('path',type=Path)
    p.add_argument('--check',action='store_true')
    p.add_argument('--quiet',action='store_true')
    args=p.parse_args()
    readings=check(args.path,args.check)
    if not args.quiet:
        for number,r in readings.items():
            print(number,r)
    print('Speakers',len(readings),'full-weight arms',sum(x['n'] for x in readings.values()))
