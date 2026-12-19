"""Match each UE footfall to its pitched attack in the recorded stereo bus.
Do not count a mixer event alone as an audible step."""
from pathlib import Path
import csv, re, json, sys
import numpy as np
import soundfile as sf
from scipy import signal

ROOT=Path(__file__).resolve().parents[1]


def mono(path):
    x,rate=sf.read(path,always_2d=True)
    return np.mean(x,axis=1),rate


def match(pcm,rate,t,label,pitch):
    raw,s=mono(ROOT/'SourceAssets/Audio/Prepared'/('S_'+label+'.wav'))
    start=max(0,round((t-.082)*rate))
    window=pcm[start:round((t+.316)*rate)]
    idx=np.arange(round(.088*rate))
    width=len(idx)
    assert len(window)>width
    high=signal.butter(2,151.,'highpass',fs=rate,output='sos')
    excerpt=signal.sosfilt(high,window)
    energy=np.r_[0.,np.cumsum(excerpt**2)]
    den=np.sqrt(np.maximum(energy[width:]-energy[:-width],1.e-13))
    prob=-1.
    for ratio in [1.,.998,1.002,.995,1.005,.99,1.01]:
        clip=np.interp(idx*s/rate*pitch*ratio,np.arange(len(raw)),raw)
        clip=signal.sosfilt(high,clip)
        score=signal.correlate(excerpt,clip,mode='valid')/(den*np.linalg.norm(clip))
        where=int(np.argmax(score))
        if score[where]>prob:
            prob=float(score[where])
            offset=1000.*((where+start)/rate-t)
            attack=(where+start)
            peak=round(1000*np.argmax(abs(clip))/rate,2)
        if prob>.64:break
    def level(v):return float(10*np.log10(1.e-12+np.mean(v*v)))
    h=rate//100
    before=level(pcm[attack-8*h:attack-h])
    hit=max(level(pcm[j:j+h]) for j in range(attack,attack+8*h,h))
    return dict(lag_ms=round(offset,3),peak_ms=round(offset+peak,3),correlation=round(prob,3),
                margin_db=round(hit-before,2))


def inspect(name):
    folder=ROOT/'Saved/Checks'/name
    sound,rate=mono(folder/'Output.wav')
    source=(ROOT/'QA'/('play_'+name+'.log')).read_text(encoding='utf-8-sig',errors='replace')
    steps=re.findall(r'BIAN tread (\d+) (\w+) ([\d.]+) ([\d.]+) (\d+)',source)
    meta=list(csv.DictReader((folder/'Mix.csv').open(encoding='utf-8-sig')))
    take=[]
    for row in meta:
        k=int(row['steps'])
        if k==len(take):continue
        assert k==len(take)+1 and k<=len(steps)
        number,clip,pitch,gain,land=steps[k-1]
        assert k==int(number)
        time=float(row['time'])
        rec=match(sound,rate,time,clip,float(pitch))
        take.append(dict(step=k,frame=int(row['frame']),time=time,clip=clip,pitch=float(pitch),
                         gain=float(gain),landing=bool(int(land)),**rec))
    assert take and len(take)==len(steps)
    (folder/'Treads.json').write_text(json.dumps(take,indent=1))
    print(name,len(take))
    for key in ['lag_ms','peak_ms','correlation','margin_db']:
        print(key,'min p10 p50 p90 max',np.round(np.percentile([r[key] for r in take],[0,10,50,90,100]),2))
    quality=[r for r in take if r['correlation']<.205]
    print('weak',len(quality), 'late',len([r for r in take if r['lag_ms']>67]))
    for r in take:
        print('%d %.4f %s %.2f ms peak %.2f ms r %.3f %.1f dB'%(r['step'],r['time'],r['clip'],
                  r['lag_ms'],r['peak_ms'],r['correlation'],r['margin_db']))
    return take


if __name__=='__main__':
    for name in sys.argv[1:]:inspect(name)
