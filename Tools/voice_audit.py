"""Build check reels from delivered lines. Metrics and timing are separate from listening."""
import json,sys,hashlib
from pathlib import Path
import numpy as np
from scipy import signal
import soundfile as sf
from voices import ROOT,RAW,roster,matches
OUT=ROOT/'SourceAssets/Audio/Prepared'
OUT.mkdir(exist_ok=True,parents=True)
def mono(f):
    data,rate=sf.read(f)
    if data.ndim>1:data=data.mean(1)
    assert np.isfinite(data).all() and np.max(np.abs(data))>.005,f.name
    return data,rate
def normalize(d,sr,target):
    active=d[np.abs(d)>min(.012,.08*np.max(np.abs(d)))]
    rms=max(1e-5,float(np.sqrt(np.mean(active**2))))
    gain=min(.92/max(abs(d)),10**(target/20)/rms)
    x=d*gain
    ramp=np.linspace(0,1,int(.008*sr))
    x[:len(ramp)]*=ramp;x[-len(ramp):]*=ramp[::-1]
    return x,gain
def stage(rows,key):
    stats=[];mix=[]
    for r in rows:
        f=RAW/(r['Id']+'.mp3')
        if not f.is_file():
            print('Missing',r['Id'])
            continue
        a,rate=mono(f)
        assert .8<len(a)/rate<15,f.name
        rec=json.loads(f.with_name(f.name+'.request.json').read_text(encoding='utf8'))
        assert matches(r,rec['request']['text'])
        al=f.with_name(f.name+'.alignment.json')
        start=0;end=len(a)/rate
        if al.is_file():
            data=json.loads(al.read_text(encoding='utf8'))['alignment']
            start=data['character_start_times_seconds'][0]
            end=data['character_end_times_seconds'][-1]
            assert end<len(a)/rate+.18,r['Id']
        a,gain=normalize(a,rate,-17.5)
        dur=len(a)/rate
        wav=OUT/('VO_'+r['Id']+'.wav')
        b=signal.resample_poly(a,32000,rate)
        sf.write(wav,b,32000,subtype='PCM_16')
        start_reel=sum(len(m) for m in mix)/16000
        mix.extend([signal.resample_poly(b,1,2),np.zeros(12000)])
        stats.append(dict(id=r['Id'],voice=r['Voice'],duration=round(dur,4),reelStart=round(start_reel,4),gain=round(gain,5),
                          peak=float(max(abs(b))),subtitleIn=round(start,4),subtitleOut=round(end,4),fromAlignment=al.is_file(),
                          sha256=hashlib.sha256(f.read_bytes()).hexdigest(),wave_sha256=hashlib.sha256(wav.read_bytes()).hexdigest()))
    if not stats:raise ValueError('No takes available for this reel')
    base=ROOT/'QA'/('Speech_'+key)
    base.with_suffix('.json').write_text(json.dumps(stats,indent=2))
    sf.write(base.with_suffix('.mp3'),np.concatenate(mix),16000,format='MP3',compression_level=.6)
    print(key,len(stats),'lines',round(sum(s['duration'] for s in stats),2),'s',flush=True)
if __name__=='__main__':
    rows=roster()
    low=int(sys.argv[1]);high=int(sys.argv[2])
    stage(rows[low-1:high],f'{low:03}_{high:03}')
