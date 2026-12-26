"""Conform the original grotto and restaurant room tones to the field bank.
Preserve the stereo image, roll off unwanted noise, turn across a
constant-power overlap and check the splice on the final PCM file.
Private Sound files stay in SourceAssets/Audio/Within.
"""
import json,hashlib,math
from pathlib import Path
import numpy as np
from scipy import signal
import soundfile as sf
ROOT=Path(__file__).resolve().parents[1]
AUDIO=ROOT/'SourceAssets/Audio'
MANIFEST=AUDIO/'field_manifest.json'
RATE=32000
TAGS={'Banquet':(1.384,111.,10030.),'Sunken':(1.732,70.,13500.)}

def conform(name):
    src,=(AUDIO/'Within'/name).glob('*.wav')
    assert src.with_suffix('.dat').is_file()
    raw,sr=sf.read(src,always_2d=True)
    assert raw.shape[1]==2 and len(raw)>sr*20
    k=math.gcd(sr,RATE)
    length,lo,hi=TAGS[name]
    x=signal.resample_poly(raw,RATE//k,sr//k,axis=0)
    x=signal.sosfilt(signal.butter(2,[lo,hi],fs=RATE,btype='bandpass',output='sos'),x,axis=0)
    n=round(length*RATE)
    phase=np.linspace(0,np.pi/2,n)[:,None]
    y=np.vstack([x[n:-n],x[-n:]*np.cos(phase)+x[:n]*np.sin(phase)])
    # Leave the first noisy aural cue dispersed through the bed. Use a
    # single scale and a soft knee to retain isolated drops and cutlery.
    g=.071/np.sqrt(np.mean(y*y))
    y=.844*np.tanh((g/.844)*y)
    dest=AUDIO/'Prepared'/('S_'+name+'.wav')
    sf.write(dest,y,RATE,subtype='PCM_16')
    y,h=sf.read(dest)
    gap=float(abs(y[0]-y[-1]).max())
    rms=float(20*np.log10(np.mean(y*y)**.5))
    assert np.isfinite(y).all() and -27<rms<-19. and gap<.042
    print(name,len(y)/h,'s',round(rms,2),'dB splice',round(gap,5))
    dig=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
    return dict(name=name,loop=True,source='Sound / '+name,master=dig(src),length=len(y)/RATE,
           peak=float(abs(y).max()),gain=float(g),sha256=dig(dest),mix='within.conform')

def solo():
    # Spatial mono at the far side of the bead curtain. Preserve the two
    # answering phrases and their pauses. Only trim the silent lead and tail.
    name='PearlWindow'
    src,=(AUDIO/'Within'/name).glob('*.wav')
    assert src.with_suffix('.dat').is_file()
    raw,sr=sf.read(src,always_2d=True)
    assert raw.shape==(1286400,2) and sr==48000
    x=raw[int(.784*sr):int(24.04*sr)].mean(1)
    x=signal.resample_poly(x,2,3)
    x[-RATE:]*=np.cos(np.linspace(0,np.pi/2,RATE))**2
    g=.884/abs(x).max()
    dest=AUDIO/'Prepared'/('S_'+name+'.wav')
    sf.write(dest,g*x,RATE,subtype='PCM_16')
    y,h=sf.read(dest)
    assert h==RATE and np.isfinite(y).all() and .042<np.sqrt(np.mean(y*y))<.067
    print(name,len(y)/h,'s',round(10*np.log10(np.mean(y*y)),2),'dB')
    dig=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
    return dict(name=name,loop=False,source='OpenAI Sound, original solo pipa, invited seat ending',
                master=dig(src),length=len(y)/RATE,peak=float(abs(y).max()),gain=float(g),
                sha256=dig(dest),mix='within.solo')

def design(meta,dest):
    assert dest==AUDIO/'Prepared'
    for name in TAGS:
        if (AUDIO/'Within'/name).exists():meta.append(conform(name))
    if (AUDIO/'Within'/'PearlWindow').exists():meta.append(solo())

if __name__=='__main__':
    meta=[v for v in json.loads(MANIFEST.read_text()) if v['name'] not in TAGS and v['name']!='PearlWindow']
    design(meta,AUDIO/'Prepared')
    MANIFEST.write_text(json.dumps(meta,indent=2))
    public=[x for x in meta if x['name'] in TAGS]
    assert len(public)==len(TAGS)
    part=[x for x in meta if x['name']=='PearlWindow']
    if part:(ROOT/'Design/Voices/PearlWindow.json').write_bytes((json.dumps(part,indent=1)+'\n').encode())
    (ROOT/'Design/Voices/Rooms.json').write_bytes((json.dumps(public,indent=1)+'\n').encode())
