"""Discover climbing samples in authored space; filter on live UE collision."""
from town import ROOT, Layout
from math import cos, sin, radians, ceil
import csv, sys
from collections import Counter


def samples(spacing=3., gap=.465):
    # One probe per short face and additional probes along long walls.
    # Include elevated terraces, roof fronts and inset balconies.
    for k, box in enumerate(Layout().boxes):
        dx, dy, dz=box['size']
        if not box['block'] or dz<1.1 or abs(box['pitch'])>1.e-4:
            continue
        x,y,z=box['p']
        for side in range(4):
            d, width=(dx,dy) if side%2==0 else (dy,dx)
            a=box['yaw']+side*90.
            vx,vy=cos(radians(a)),sin(radians(a))
            for i in range(ceil(width/spacing)):
                slide=width*((i+.5)/ceil(width/spacing)-.5)
                # 1.95m floor probes overlap by .22m. Reject a point
                # when its headroom or foot support is missing in engine.
                for j in range(ceil((dz-1.)/1.73)):
                    h=z-dz*.5+j*1.73
                    yield [k,box['name'],side,i,j,
                           round(100*(x+vx*(d*.5+gap)-vy*slide),3),
                           round(100*(y+vy*(d*.5+gap)+vx*slide),3),
                           round(100*h+191,3), a+180,
                           round(100*(z+dz*.5),3),round(gap*100,3)]


def build(spacing=3.,gap=.465):
    data=list(samples(spacing,gap))
    with (ROOT/'QA/Facades.csv').open('w',newline='',encoding='utf-8') as f:
        csv.writer(f).writerows(data)
    print('bands',len(data),'faces',len(set((d[0],d[2]) for d in data)),
          'strips',len(set((d[0],d[2],d[3])for d in data)))


def report(case):
    with (ROOT/'Saved/Checks'/case/'Facades.csv').open(encoding='utf-8-sig') as f:
        rows=list(csv.DictReader(f))
    info=Counter(r['outcome'] for r in rows)
    print(case,dict(info))
    seen=[r for r in rows if r['outcome'] not in ['floor','buried','short','offset','inside','duplicate']]
    print('open',len(seen),'faces',len({(r['id'],r['side']) for r in seen}),'bodies',len({r['id'] for r in seen}))
    for code in ['miss','slip','stuck','blocked','fall','thin']:
        problem=[r for r in rows if r['outcome']==code]
        if not problem:continue
        print(code,len(problem),Counter(r['name'] for r in problem).most_common(20))
        count=Counter()
        for r in problem:
            k=r['name']
            if count[k]>2:continue
            count[k]+=1
            print(' ',*(r[j] for j in ('id','name','side','x','y','start','yaw','top','dz','max','dx','last','under','head','flat')))


if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]!='--build':
        for case in sys.argv[1:]:report(case)
    else:build(*(float(x) for x in sys.argv[2:]))
