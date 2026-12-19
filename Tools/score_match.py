"""Pitch-aware cue alignment against the actual UE stereo output.
Reference windows are selected only from dry source energy. A second,
non-play window is measured with the identical pitch and latency search.
"""
from pathlib import Path
import csv, json, math, sys, itertools
import numpy as np
import scipy.signal as sig
import soundfile as sf
ROOT=Path(__file__).resolve().parents[1]
# Preserve the 5.9 kHz whistle and overtones of the bronze bells at source rate.
HZ=32000
def mono(file):
    y,sr=sf.read(file,always_2d=True)
    common=math.gcd(HZ,sr)
    return sig.resample_poly(y.mean(axis=1),HZ//common,sr//common).astype('float32')

def ref(key):
    y=mono(ROOT/'SourceAssets/Audio/Prepared'/('S_'+key+'.wav'))
    # Most energetic contiguous 750 ms of the file, including attack if present.
    size=min(len(y)-10,int(.75*HZ))
    E=np.cumsum(np.r_[0.,y.astype('float64')**2])
    start=int(np.argmax(E[size:]-E[:-size]))
    return y[start:start+size],start/HZ

def match(master,at,wave,offset,bound):
    # Search only within the timing tolerance of an actual fired sample.
    drift=.078
    start=round((at-drift+offset)*HZ)
    n=int(HZ*drift*2)+len(wave)+int(.031*HZ)
    target=master[start:start+n]
    squares=np.cumsum(np.r_[0.,target.astype('float64')**2])
    best=(-1.,0.,0.,0.)
    p=np.arange(len(wave))
    def scan(rates):
        nonlocal best
        for rate in rates:
            if not 1.-bound-.000001<=rate<=1.+bound+.000001:continue
            x=np.interp(np.arange(0.,len(wave)-1.,rate),p,wave).astype('float32')
            h=sig.correlate(target,x,mode='valid',method='fft')
            denom=np.maximum((squares[len(x):]-squares[:-len(x)])*np.dot(x,x),1.e-18)**.5
            c=h/denom
            q=int(np.argmax(c))
            delay=(start+q)/HZ-offset/rate-at
            if c[q]>best[0] and abs(delay)<=drift:
                best=float(c[q]),float(rate),round(delay*1000,3),float(h[q]/np.dot(x,x))
    scan(np.linspace(1.-bound,1.+bound,1+round(bound*2/.00025)))
    scan(np.arange(best[1]-.00025,best[1]+.00026,.000025))
    return best

def run(stem):
    base=ROOT/'Saved/Checks'/stem
    rows=list(csv.DictReader((base/'Mix.csv').open()))
    blocks=[list(v) for k,v in itertools.groupby(rows,key=lambda s:s['mode']) if k=='12']
    stage=next(r for r in blocks if 29.7<float(r[-1]['time'])-float(r[0]['time'])<30.2)
    zero=float(stage[0]['time'])
    wet=mono(base/'Output.wav')
    events=[(.072,'WoodClap'),(.958,'RainBell'),(4.611,'Plunge'),(13.262,'Warble'),(14.286,'Gong'),
            (16.725,'Pan'),(17.558,'RainBell'),(22.378,'Gong'),(25.171,'Plunge'),(27.164,'WoodClap')]
    data=[]
    for t,key in events:
        a,b=ref(key)
        corr,rate,dt,gain=match(wet,zero+t,a,b,.013)
        floor=match(wet,2.21+t,a,b,.013)[0]
        data.append(dict(event=key,t=t,fit=corr,pitch=rate,offsetMs=dt,gain=gain,control=floor))
        print('%10s %6.3f %.3f ref %.3f detune %.5f latency %.2f'%(key,t,corr,floor,rate,dt))
    goal={k:max(e['fit'] for e in data if e['event']==k) for _,k in events}
    valid=all(q>.28 for q in goal.values()) and all(e['fit']>e['control']+.12 for e in data)
    (ROOT/'QA'/(stem+'_shadow_sound.json')).write_text(json.dumps(dict(passAll=valid,best=goal,zero=zero,records=data),indent=1))
    return valid
if __name__=='__main__':
    if not run(sys.argv[1]):raise SystemExit(1)
