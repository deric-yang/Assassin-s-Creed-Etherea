"""An unfurling leaf, the dry crunch and the quick sequence of air bubbles
as a carp closes its mouth. Generated from time-varying filters/modes, no samples."""
import numpy as np
import scipy.signal as signal
import soundfile as sf
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'SourceAssets/Audio/Prepared'
HZ=48000

def make(key,index):
    rng=np.random.default_rng(1204+index*147+1844*['Husk','Flake','Sip','Droplet'].index(key))
    U=rng.uniform
    N=int(dict(Husk=.79,Flake=.409,Sip=.526,Droplet=.535)[key]*HZ)
    t=np.arange(N)/HZ
    def band(lo,hi):
        x=signal.sosfilt(signal.butter(3,[lo,hi],fs=HZ,btype='bandpass',output='sos'),rng.standard_normal(N))
        return x/np.std(x)
    def env(start,duration,rise=.001):
        age=np.maximum(t-start,0.)
        return -np.expm1(-age/rise)*np.exp(-age/duration)
    def plip(start,duration,base,sweep,rise):
        # A tiny trapped bubble shrinks, increasing its resonant frequency.
        u=np.maximum(t-start,.0)
        phase=2.*np.pi*base*((1.+sweep)*u-sweep*rise*(-np.expm1(-u/rise)))
        return env(start,duration,.0007)*np.sin(phase)
    if key in ('Sip','Droplet'):
        big=key=='Sip'
        body=band(90,584)
        fluff=band(321,4612)
        air=band(2144,8753)
        y=.14*body*env(.0,.053,.011) if big else np.zeros(N)
        if big:
            start=U(.005,.011)
            fundamental=U(190.,376.)
            y+=.43*plip(start,.016,fundamental,.451,.0172)
            y+=.084*fluff*env(.013,.039,.012)
            y+=.31*plip(U(.026,.044),.02,fundamental*1.41,.35,.023)
        for j in range(8 if big else 13):
            start=(.035+U(0,.164)**1.186) if big else j*.017+U(.0,.031)
            a=U(.43,1.)*np.exp(-start*3.8)
            f=U(518.,1943.) if big else U(996.,2927.)
            y+=a*(.223*plip(start,U(.0033,.0099),f,U(.153,.626),U(.004,.017))+
                  .048*fluff*env(start,.008)+.037*air*env(start,.012,.0006))
        if big:y+=.027*air*env(.032,.049,.022)
    else:
        leaf=key=='Husk'
        low=band(369.,1731.)
        mid=band(1104.,5186.)
        high=band(5420.,11699.)
        y=(low*.086+mid*.121+high*.064)*env(.0,.13 if leaf else .045,.051 if leaf else .004)
        count=61 if leaf else 21
        for j in range(count):
            if leaf:
                start=j/count*U(.38,.461)
                strength=.59+.31*np.sin(j*.3+index)
            else:
                start=U(0.,.203)*(j/count)**.756
                strength=.911*np.exp(-start*11.)
            y+=strength*U(.411,1.)*env(start,U(.002,.013),U(.00011,.0013))*(.173*low+.236*mid+.158*high)
        if leaf:
            y+=.137*low*env(.303,.067,.013)+.056*high*env(.327,.118,.013)
        else:
            y+=.139*env(.011,.0033)*mid+.21*env(.008,.016)*low
    for a,d in ((.084,.031),(.098,.056),(.061,.101),(.041,.152)):
        y[int(HZ*d):]+=y[:-int(HZ*d)]*a
    y*=np.clip((t[-1]-t)/.051,0,1)
    return .817*y/np.max(abs(y))

def export():
    file=OUT.parent/'field_manifest.json'
    source='Tools/sow_sound.py'
    table=[q for q in json.loads(file.read_text()) if q.get('source')!=source]
    reel=[]
    for j in range(4):
        for key in ['Husk','Flake','Droplet','Sip']:
            y=make(key,j)
            name=key+str(j+1)
            path=OUT/('S_'+name+'.wav')
            sf.write(path,y,HZ,subtype='PCM_16')
            digest=hashlib.sha256(path.read_bytes()).hexdigest()
            table.append(dict(name=name,source=source,loop=False,length=round(len(y)/HZ,6),channels=1,frequency=HZ,sha256=digest))
            reel.extend([y,np.zeros(int(HZ*.11))])
    file.write_text(json.dumps(table,ensure_ascii=False,indent=1))
    sf.write(ROOT/'QA/Kin/Leaf.wav',np.concatenate(reel),HZ)
if __name__=='__main__':export()
