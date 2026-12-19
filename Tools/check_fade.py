"""Compare the offset of each audible opening stem with the actual recorded UE output.
A delay in source allocation alone is not a discontinuity. Report fitted gains in 100 ms bins.
"""
from pathlib import Path
import json, sys
import numpy as np
import soundfile as sf
import scipy.signal as sig

ROOT=Path(__file__).resolve().parents[1]

def analyse(name):
    folder=Path(name)
    if not folder.is_dir():folder=ROOT/'Saved/Checks'/name
    header=sf.info(folder/'Output.wav')
    hz=header.samplerate
    t=round(hz*.1)
    frames=t*31
    x=sf.read(folder/'Output.wav',frames=frames,always_2d=True)[0].mean(1)
    if len(x)!=frames:raise ValueError('Need 3.1 seconds or more')
    def db(w):return float(20*np.log10(max(1.e-8,np.sqrt(np.mean(w*w)))))
    bins=[round(db(p),1) for p in x.reshape(-1,t)]
    jumps=np.diff(bins)
    # Measure only jumps that land in the audible part of the intro.
    out=dict(hz=hz,source=str(folder.resolve().relative_to(ROOT)),dbFS=bins,
             audibleRise=max([round(float(j),1) for j,level in zip(jumps,bins[1:]) if level>-52.]+[0.]), stems={})
    for key in ['RoofRain','Market']:
        a,hz0=sf.read(ROOT/'SourceAssets/Audio/Prepared'/('S_'+key+'.wav'),always_2d=True)
        y=sig.resample_poly(a[:hz0*5].mean(1),hz,hz0)
        delay=int(sig.correlate(x,y,method='fft').argmax())-len(y)+1
        record=dict(samples=delay,offset=round(delay/hz,4))
        shifted=np.zeros(frames)
        if -len(y)<delay<frames:
            n=min(frames-max(0,delay),len(y)-max(0,-delay))
            shifted[max(0,delay):max(0,delay)+n]=y[max(0,-delay):max(0,-delay)+n]
        gain=[np.sum(p*q)/(np.sum(q*q)+1e-12) for p,q in zip(x.reshape(-1,t),shifted.reshape(-1,t))]
        record['fit']=round(float(np.corrcoef(x,shifted)[0,1]),3)
        record['gain']=[round(float(v),4) for v in gain]
        out['stems'][key]=record
    out['quietStart']=max(bins[:10]) < -49 and out['audibleRise']<9 and max(bins[19:30])>-48
    dest=ROOT/'QA'/(folder.name+'_onset.json')
    dest.write_text(json.dumps(out,indent=1))
    print(folder.name,[(k,q['offset'],q['fit']) for k,q in out['stems'].items()],
          'rise',out['audibleRise'],'dB, sampled RMS',bins[::4])
    return out
if __name__=='__main__':
    for s in sys.argv[1:]:analyse(s)
