"""Optical check for -PoolStudy. Read the water pixels, independent of actor flags."""
from pathlib import Path
import json,sys,math,re
import numpy as np
from PIL import Image
from mountain_score import open_at
root=Path(__file__).resolve().parents[1]
def timings():
    s=(root/'Source/Bianjing/RiverProbe.cpp').read_text(encoding='utf8')
    s=s.split('P->Mountain->Measure(*P);')[1].split('const float At[]={')[1].split('};')[0]
    return [float(i.replace('f','')) for i in s.split(',')]

def project(side,t,width,height):
    x,y,z=116.61978468-.457*t,36.+side*(2.79510721+.128*t),6.45793163+.238*t-4.905*t*t
    dx,dy,dz=x-107.66,y-36.,z-4.61
    az=math.atan2(3.85-4.61,116.27-107.66)
    f=.5*width/math.tan(math.radians(41.))
    d=dx*math.cos(az)+dz*math.sin(az)
    return round(width*.5+f*dy/d),round(height*.5-f*(dz*math.cos(az)-dx*math.sin(az))/d)

def sample(x,side,t):
    h,w=x.shape
    i,j=project(side,t,w,h)
    r=max(2,round(.0048*w))
    # Compare the core with two bare-air strips at the same height.
    region=lambda k:np.mean(x[j-r:j+r,i+k-r:i+k+r])
    return float(region(0)-.5*(region(r*5)+region(-r*5)))

def measure(name):
    folder=Path(name)
    if not folder.is_dir():folder=root/'Saved/Checks'/folder
    samples=np.array([.52,.607,.692,.777,.858,.939,1.019])
    rows=[]
    for index,t in enumerate(timings()):
        shot=folder/f'Spring{index:02d}.png'
        if not shot.exists():continue
        pic=np.asarray(Image.open(shot).convert('RGB'),float)
        # Use the neutral component. A red eave lantern behind the left jet
        # can be just as bright as water in sRGB luminance, but not in all channels.
        gray=np.min(pic,axis=2)
        rows.append(dict(index=index,t=t,p=[np.asarray([sample(gray,s,u) for u in samples]) for s in (-1,1)]))
    base=np.median([row['p'] for row in rows if row['t']<6.7],0)
    expected=correct=false_on=missed=0
    for row in rows:
        t=row['t']
        out=[]
        for ix,s in enumerate((-1,1)):
            observed=row['p'][ix]-base[ix]
            sign=np.asarray([open_at(s,t-q) for q in samples])
            # Eliminate ambiguous samples within two frames of a transition.
            delta=np.asarray([max(abs(open_at(s,t+e-q)-v) for e in [-.074,.074]) for q,v in zip(samples,sign)])
            label=(sign>=.92)&(delta<.1)
            dark=(sign<=.01)&(delta<.1)
            seen=observed>24.
            expected+=int(np.sum(label))
            correct+=int(np.sum(label&seen))
            missed+=int(np.sum(label&~seen))
            false_on+=int(np.sum(dark&seen))
            out.append(dict(liquid=int(np.sum(label)),lit=int(np.sum(seen)),median=round(float(np.median(observed)),1),
                            gap=[round(float(z),1) for z in observed],pattern=''.join('+' if a else '-' if b else '?' for a,b in zip(label,dark))))
        row.pop('p')
        row['sides']=out
        if 6.7<t<31.5:
            print('%02d %.3f'%(row['index'],t),*(f"{o['pattern']} {o['lit']} {o['median']:5.1f}" for o in out))
    assert rows
    result=dict(source=folder.name,frames=len(rows),positive=expected,confirmed=correct,missed=missed,false_on=false_on)
    print(result)
    result['trace']=rows
    (root/'QA'/f'{folder.name}_water.json').write_text(json.dumps(result,indent=1))
    if len(rows)!=36 or correct<.94*expected or false_on>=6:raise SystemExit(1)
if __name__=='__main__':measure(sys.argv[1])
