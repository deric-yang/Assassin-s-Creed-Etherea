"""Four deterministic physical sketches of folded paper, reed and a pair
of suspended bells. No input recordings."""
import numpy as np
import scipy.signal as signal
import json,hashlib,soundfile as sf
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
DEST=ROOT/'SourceAssets/Audio/Prepared'
HZ=48000
def wave(j):
    rng=np.random.default_rng(1218+569*j)
    t=np.arange(round(2.15*HZ))/HZ
    def noise(bounds):
        x=signal.sosfilt(signal.butter(2,bounds,fs=HZ,btype='bandpass',output='sos'),rng.normal(size=len(t)))
        return x/np.std(x)
    def ed(start,duration,rise=.001):
        age=np.maximum(t-start,0.)
        return -np.expm1(-age/rise)*np.exp(-age/duration)
    def ring(start,f,life):
        modes=((1.,1.,1.),(1.008,.41,.88),(1.782,.245,.61),(2.443,.23,.55),(3.76,.051,.36))
        return sum(a*ed(start,life*b)*np.sin(2*np.pi*f*q*(t-start)) for q,a,b in modes)
    # The fingertip moves first and a wooden pin goes slightly eccentric.
    bamboo=noise((522,1920))
    silk=noise((1100,6400))
    y=.079*silk*ed(.009,.128,.031)+.136*bamboo*ed(.007,.024,.005)
    y+=.131*ring(0.,635+j*19.,.093)
    start=.021
    for n in range(13):
        beat=.055+.042*(n*.36)**1.4+rng.uniform(-.012,.012)
        y+=ed(start,.022,.011)*(.166*bamboo+.079*silk)*np.exp(-n*.168)
        y+=ed(start,.031,.012)*silk*.029
        start+=beat
    y+=.085*noise((264,763))*ed(.0,.531,.11)
    y+=.242*ring(.112+rng.uniform(-.014,.029),(1326 if j%2==0 else 1769)+rng.uniform(-9,9),.436)
    y+=.178*ring(rng.uniform(.216,.347),(1769 if j%2==0 else 1326)+rng.uniform(-7,7),.34)
    y+=.058*ring(.49+j*.031,1321,.297)
    for i in [.031,.046,.107]:
        y[int(HZ*i):]+=y[:-int(HZ*i)]*.11
    y=np.tanh(.91*y)
    y*=np.clip((t[-1]-t)/.1,0,1)
    return .846*y/np.max(abs(y))
def export():
    file=DEST.parent/'field_manifest.json'
    source='Tools/hawker_sound.py'
    table=[q for q in json.loads(file.read_text()) if q.get('source')!=source]
    reel=[]
    for j in range(4):
        y=wave(j)
        name='WheelFlower'+str(j+1)
        path=DEST/('S_'+name+'.wav')
        sf.write(path,y,HZ,subtype='PCM_16')
        digest=hashlib.sha256(path.read_bytes()).hexdigest()
        table.append(dict(name=name,source=source,loop=False,length=round(len(y)/HZ,6),channels=1,frequency=HZ,sha256=digest))
        reel.append(y)
    file.write_text(json.dumps(table,ensure_ascii=False,indent=1))
    sf.write(ROOT/'QA/Kin/ToyBells.wav',np.concatenate(reel),HZ)
if __name__=='__main__':export()
