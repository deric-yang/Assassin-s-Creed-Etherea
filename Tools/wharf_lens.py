"""The four banks in the riverwalkWings check. Read continuous follow or offering views only."""
from math import dist,isfinite
import argparse
from pathlib import Path

def signs(q):
    return (-1 if q[4]<0 else 1,-1 if q[5]<0 else 1)

def samples(path):
    frames={}
    with path.open(encoding='utf-8-sig',errors='replace')as f:
        for line in f:
            data=line.partition('BIAN wharf ')[2]
            if not data:continue
            row=tuple(float(v) for v in data.split())
            if len(row)!=12 or not all(map(isfinite,row)):raise ValueError(data[:110])
            frames[int(row[0])]=row
    for k in sorted(frames):
        yield frames[k]

def records(path,hz,one=False,verbose=False,strict=True):
    banks={(-1,1):'Mulberry',(1,1):'Granary',(1,-1):'Oil',(-1,-1):'Dyers'}
    if one:banks={(-1,1):'Mulberry'}
    rows=list(samples(path))
    if not rows:raise ValueError('No wharf data')
    bad=[]
    seen=0
    for sign,name in banks.items():
        held=[i for i,v in enumerate(rows)if v[1]==1 and signs(v)==sign]
        if not held:
            print(name,'no offering')
            bad.append(name)
            continue
        i=held[0]
        start=i-round(1.38*hz)
        if name=='Dyers':
            # The fourth landing cuts away at FRiverWings::Start (4.58 s).
            # Require that cut and check every preceding, uninterrupted frame.
            end=next((j for j in range(i,len(rows))if rows[j][1]==2),len(rows))
            if end==len(rows) or abs(end-i-4.58*hz)>2 or rows[end][0]!=rows[end-1][0]+1:
                print(name,'unexpected start of flight')
                bad.append(name)
                continue
        else:
            end=i+round(5.46*hz)
        if start<0 or end>len(rows) or any(v[1]!=1 for v in rows[i:end]):
            print(name,'short trace')
            bad.append(name)
            continue
        strip=rows[start:end]
        if any(b[0]!=a[0]+1 or b[1]==2 for a,b in zip(strip,strip[1:])):raise ValueError(name+' discontinuous')
        def measure(i,j):
            goal=[]
            for a,b in zip(rows[i:j],rows[i+1:j+1]):
                dp=dist(a[7:10],b[7:10])
                dy=max(abs((a[k]-b[k]+180)%360-180)for k in (10,11))
                goal.append((dp/100*hz,dy*hz,int(b[0])))
            return goal
        lead=measure(start,i)
        action=measure(i,end-1)
        catch=[v for v in lead if v[0]>12 or v[1]>144]+[v for v in action if v[0]>25 or v[1]>414]
        if catch:bad.append(name)
        seen+=len(strip)
        print('%s  enter #%d range %.1f cm speed %.2f offer %.2f m/s turn %.1f,%0.1f deg/s alerts %d'%(name,rows[i][0],min(a[3]for a in rows[start:i+1]),max(lead)[0],max(action)[0],max(a[1]for a in lead),max(a[1]for a in action),len(catch)))
        if catch or verbose:
            stamp=int(max(lead+action)[2] if not catch else catch[0][2])
            print('frame offer lift arm pivot xyz eye xyz yaw pitch')
            for row in strip:
                if abs(row[0]-stamp)<=5:print(' '.join(str(round(v,1))for v in row))
    print(seen,'samples',hz,'Hz')
    if bad and strict:raise ValueError('Check camera motion at '+', '.join(bad))
    return not bad

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('log',type=Path)
    ap.add_argument('--hz',type=int,choices=[20,30,60],required=True)
    ap.add_argument('--one',action='store_true')
    ap.add_argument('--verbose',action='store_true')
    args=ap.parse_args()
    records(args.log,args.hz,args.one,args.verbose)
