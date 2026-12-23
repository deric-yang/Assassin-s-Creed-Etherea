"""Offline rendering for the Bianjing score. See Design/EastWind.md.

The six scores are in east_wind.py. Synthesised resonators, dry CC0 single
notes, and four readings from the game's own cast. No service at runtime.
"""
from pathlib import Path
import argparse
import hashlib
import json
import math
import functools
import re
from concurrent.futures import ThreadPoolExecutor
import urllib.request
import numpy as np
import soundfile as sf
from scipy import signal

ROOT=Path(__file__).resolve().parents[1]
BANK=ROOT/'SourceAssets/Audio/EastWind'
OUT=ROOT/'SourceAssets/Audio/Score'
SOURCES=ROOT/'Design/Voices/Instruments.json'
TRACKS=ROOT/'Design/Voices/Score.json'
RATE=32000
TAU=2*math.pi
RACK=set()
# Nominal seconds, usable length, central tuning, measured on the isolated plucks.
PLUCKS=[
    (11.952,1.31,73.98),(17.224,1.46,71.99),
    (24.264,1.22,66.95),(29.960,2.02,64.93),(38.184,2.31,61.94),
    (43.976,1.97,60.08),(50.968,1.56,57.06),(53.832,1.65,57.06),
    (74.496,1.81,55.06),(77.944,1.91,55.07),(80.880,1.68,53.15),
    (96.232,1.95,60.06),(104.,1.77,57.04),(110.448,1.29,54.91)]
VEL={'h':.66,'z':.73,'g':.61,'a':.51,'t':.49,'e':.43,'s':.58,
     'p':.47,'m':.44,'w':.35,'c':.42,'r':.34,'b':.38,'v':.235}
POS={'h':-.25,'z':.21,'g':-.22,'a':-.08,'t':.17,'e':.045,'s':.12,
     'p':-.06,'m':.23,'w':-.38,'c':.44,'r':-.24,'b':.12,'v':-.16}
# h harp, z zheng, g damped zheng, a high/t low recorders, e bowed
# s short bow, p frame, m muted frame, w block, c bell, r reed air,
# b spun string, v washed silk.


def gain(n):
    return 10.**(n/20.)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def data(path):
    return json.loads(path.read_text(encoding='utf8'))


def store(path,obj):
    path.write_bytes((json.dumps(obj,ensure_ascii=False,indent=1)+'\n').encode('utf8'))


def fetch():
    def get(entry):
        dest=BANK/entry['file']
        assert BANK.resolve() in dest.resolve().parents
        dest.parent.mkdir(parents=True,exist_ok=True)
        if not dest.exists():
            ref=entry['url']
            assert ref.startswith(('https://raw.githubusercontent.com/','https://cdn.freesound.org/'))
            blob=urllib.request.urlopen(ref,timeout=65).read()
            assert hashlib.sha256(blob).hexdigest()==entry['sha256'],dest.name
            dest.write_bytes(blob)
        assert sha(dest)==entry['sha256'],dest
    with ThreadPoolExecutor(4) as pool:list(pool.map(get,data(SOURCES)['files']))


def rms(x):
    return np.sqrt(np.mean(np.square(x)))


def normal(x,body=.24):
    """Use the loudest RMS window so a plucked note can keep its attack."""
    n=min(len(x),int(RATE*body))
    e=np.cumsum(np.r_[0.,np.square(x)],dtype=float)
    level=np.sqrt(np.max(e[n:]-e[:-n])/n)
    return x/max(level,abs(x).max()/6.9,.00001)


def filt(x,cut,style='lowpass',order=2):
    return signal.sosfilt(signal.butter(order,cut,btype=style,fs=RATE,output='sos'),x).astype('f')


def circulating_filter(x,cut,style='lowpass',order=2):
    n=RATE//4
    w=np.concatenate((x[..., -n:],x),axis=-1)
    return filt(w,cut,style,order)[...,n:]


def tune(name):
    m=re.search(r'([a-g])([#b]?)([1-7])_',name.lower())
    if not m and 'wood' in name:return 60
    if not m and 'HDrum' in name:return 48
    octave=int(m[3])-(2 if 'erhu' in name else 0)
    return 24+octave*12+(0,2,4,5,7,9,11)['cdefgab'.index(m[1])]+{'#':1,'b':-1,'':0}[m[2]]


@functools.lru_cache(None)
def sources(kind):
    if kind in ('z','g'):return [('Zheng.mp3',p[2],i) for i,p in enumerate(PLUCKS)]
    template={'h':'VCSL/EWHarp*','a':'VCSL/AltRec*','t':'VCSL/TenRec*',
              'e':'aliexpress-erhu/*_sus*','s':'aliexpress-erhu/*_stac*',
              'p':'VCSL/HDrumL_Hit_v*','m':'VCSL/HDrumL_HitMuted_v*','w':'VCSL/wood*'}[kind]
    return [(p.relative_to(BANK).as_posix(),tune(p.name),-1) for p in sorted(BANK.glob(template+'.wav'))]


@functools.lru_cache(None)
def sample(name,k):
    with sf.SoundFile(BANK/name) as f:
        hz=f.samplerate
        if k>=0:
            start,span,_=PLUCKS[k]
            f.seek(round((start-.093)*hz))
            count=round((span+.125)*hz)
        else:count=hz*9
        a=f.read(count,dtype='float32',always_2d=True).mean(axis=1)
    r=math.gcd(hz,RATE)
    a=signal.resample_poly(a,RATE//r,hz//r)
    a=filt(a,82 if k>=0 else 31,'highpass')
    i=np.argmax(abs(a)>.062*np.max(abs(a)))
    x=a[max(0,i-int(RATE*(.004 if k>=0 else .024))):]
    if 'wood' in name or 'HDrum' in name:return normal(x,.109)
    return normal(x,.258)


def curve(t,begin,end):
    x=np.clip((t-begin)/(end-begin),0.,1.)
    return x*x*(3.-2.*x)


def envelope(x,rise,release):
    n=min(round(RATE*rise),len(x)//2)
    m=min(round(RATE*release),len(x)//2)
    x[:n]*=curve(np.arange(n),-.5,n)
    if m:x[-m:]*=curve(np.arange(m),m-.5,-.5)
    return x


def string(kind,pitch,d,phase,rng):
    f=440.*2**((pitch-69.)/12.)
    bell=kind=='c'
    if bell:d+=2.82
    t=np.arange(round(d*RATE))/float(RATE)
    if bell:
        # A bell of undamped bronze with two slightly split standing modes.
        partials=[(.51,.26,1.4),(1.,1.,1.17),(1.002,.36,.58),(1.2,.12,.78),
                  (1.508,.35,.74),(2.01,.44,.41),(2.71,.14,.196),(3.04,.1,.18),(4.18,.07,.1)]
        x=sum(a*np.sin(TAU*ratio*f*t+phase)*np.exp(-(1.15/life)*t)
              for ratio,a,life in partials)
        return normal(envelope(x.astype('f'),.003,.658))
    if kind=='r':
        # A reed joining from a breath below the fundamental.
        v=rng.uniform(4.1,5.1)
        lip=np.sin(TAU*v*t+phase)*curve(t,.17,.65)
        cycle=TAU*f*np.cumsum(1.-.038*np.exp(-31.*t)+.0031*lip)/RATE+phase
        breath=filt(rng.normal(size=len(t)).astype('f'),(500.,4480.),'bandpass')
        x=np.sin(cycle)+.262*np.sin(2*cycle)+.119*np.sin(3*cycle)*np.exp(-1.4*t)+.08*breath
        x*=.77+.023*lip+.126*np.sin(math.pi*t/d)
        return normal(envelope(x.astype('f'),.121,.307))
    # A softly bowed string under the tune. Two fingers drift in opposition
    # and the overtones dim as the bow reaches the end of each stroke.
    x=np.zeros(len(t))
    for detune in [-.0025,.0018]:
        phase=rng.random()*TAU
        u=TAU*f*(1.+detune)*t+.093*np.sin(TAU*5.32*t+phase)+phase
        for a in range(1,8 if kind=='b' else 5):
            x+=np.sin(u*a)/(a**1.87)*(.78+.17*np.sin(t*2.711+phase*a))
    return normal(envelope(x.astype('f'),.57 if kind=='b' else 1.28,.73 if kind=='b' else 1.67))


def voice(kind,key,seconds,lean,rng,release):
    if kind in 'crbv':return string(kind,key,seconds,rng.random()*TAU,rng)
    group=sources(kind)
    priority=[abs(key-v)+rng.uniform(0,1.37 if kind in 'hzgs' else .69) for name,v,k in group]
    name,pitch,k=group[np.argmin(priority)]
    RACK.add(name)
    a=sample(name,k)
    mult=2.**((key-pitch+rng.uniform(-.033,.033))/12.)
    if kind in 'mwp':
        mult=rng.uniform(.929,1.071)*2.**((key-pitch)/12.)
        seconds=1.29 if kind!='w' else .43
    d=min(seconds,len(a)/RATE/mult)
    n=round(d*RATE)
    idx=np.arange(n,dtype=float)
    if lean:
        t=idx/RATE
        # Pull the pressed string up to pitch, settling without a key jump.
        bend=lean*np.exp(-t/min(.055,d*.28))
        if lean<0 and d>1.1:bend+=.087*np.sin(TAU*5.6*t)*curve(t,.25,.48)
        idx=np.cumsum(2.**(bend/12.))-1.
    y=np.interp(mult*idx,np.arange(len(a)),a,right=0.).astype('f')
    y=envelope(y,.0028 if kind not in 'eats' else .024,min(d*.39,release))
    if kind in 'zhg':
        y=filt(y,rng.uniform(4300.,7600.) if kind!='g' else 2170.)
    if kind in 'es':y=filt(y,3530.)
    return y


def circular(x,n):
    extra=len(x)-n
    out=x[:n].copy()
    if extra>0:out[:extra]+=x[n:]
    return out


def space(x,rt60,early,rng):
    t=np.arange(round(rt60*RATE))/RATE
    impulse=rng.normal(size=len(t))*curve(t,early,.081+early)*np.exp(-6.907*t/rt60)
    impulse=filt(impulse,4750.,order=1)
    impulse*=.84/np.linalg.norm(impulse)
    for j,g in enumerate([.42,-.23,.19,.17,-.17,.136,.131]):
        impulse[round(RATE*(early+j*.012+rng.uniform(0,.009)))]+=g
    wet=circular(signal.oaconvolve(x,impulse),len(x))
    return circulating_filter(circulating_filter(wet,120.,'highpass',1),5560.)


def room(x,tail,predelay,rng):
    return np.column_stack([space(x[:,i]*.697+x[:,1-i]*.303,tail,predelay,rng) for i in (0,1)])

SCALE={'1':0,'2':2,'3':4,'4':5,'5':7,'6':9,'7':11,'8':12,'9':14,'A':16,'B':17,'C':19,'D':21}


def midi(token,tonic):
    return tonic+SCALE[token[0]]+12*(token.count('+')-token.count('-'))


class Players:
    def __init__(self,title,bpm,meter,bars,tonic,seed,tail=2.1,send=.38):
        self.title,self.bpm,self.meter,self.bars,self.tonic=title,bpm,meter,bars,tonic
        self.rng=np.random.default_rng(seed)
        self.sec=60./bpm
        self.span=round(RATE*meter*bars*self.sec)
        self.dry=np.zeros((self.span,2),dtype='f')
        self.voices=np.zeros_like(self.dry) if title=='Censer' else None
        self.tail,self.send=tail,send
        self.order=0
        self.energy=1.

    def place(self,x,at,pan,volume,dest=None):
        p=int(round(RATE*at))%self.span
        where=self.dry if dest is None else dest
        assert len(x)<len(where)
        for c in (0,1):
            u=volume*math.sqrt(.5+(.5 if c else -.5)*pan)
            n=min(len(x),self.span-p)
            where[p:p+n,c]+=x[:n]*u
            if n<len(x):where[:len(x)-n,c]+=x[n:]*u

    def add(self,kind,beat,key,length,level=1.,pan=None,lean=0.,right=None,offset=0.):
        self.order+=1
        if isinstance(key,str):key=midi(key,self.tonic)
        if not 29<=key<=93:raise ValueError((self.title,kind,key,beat))
        release={'h':.288,'z':.224,'g':.128,'a':.104,'t':.155,'e':.154,'s':.076}.get(kind,.266)
        width=length*self.sec
        pitch=key
        if kind in 'zhg':width+=.127 if kind=='g' else min(.63,.277*width+.175)
        if kind in 'aet':width+=min(.09,.034*width+.039)
        if right is not None:width=right
        x=voice(kind,pitch,width,lean,self.rng,release)
        jitter=min(.024,.034*self.sec)
        when=beat*self.sec+offset+self.rng.uniform(-jitter,jitter)
        if pan is None:pan=POS[kind]
        self.place(x,when,np.clip(pan+self.rng.uniform(-.083,.083),-.89,.89),
                   VEL[kind]*level*self.energy*self.rng.uniform(.899,1.048))

    def line(self,kind,bar,phrase,level=1.,octaves=0,pan=None,lag=0.):
        """Numbered scale degrees. Colon lengths in eighths. Validate every bar."""
        for j,measure in enumerate(phrase.strip().split('|')):
            if measure.strip()=='.':continue
            cursor=0.
            for cell in measure.split():
                note,_,span=cell.partition(':')
                count=float(span or 1.)
                if note!='0':
                    key=midi(note.strip('/~!^,'),self.tonic+12*octaves)
                    when=(j+bar)*self.meter+cursor*.5
                    dynamics=1. if cursor%2==0 else .864
                    if '!' in note:dynamics*=1.216
                    if ',' in note:dynamics*=.642
                    if '^' in note:
                        self.add('z' if kind=='g' else kind,when-.186,key+2,.18,level*.54,pan,right=.124)
                    lean=-1.12 if '/' in note else (.76 if '~' in note else 0.)
                    self.add(kind,when,key,count*.5,level*dynamics,pan,lean,offset=lag)
                cursor+=count
            if abs(cursor-2*self.meter)>.0001:raise ValueError((self.title,bar+j,measure,cursor))

    def sweep(self,kind,beat,degrees,delay=.094,level=.64,octaves=0,pan=None):
        pitch=[midi(t,self.tonic+12*octaves) for t in degrees.split()]
        for j,p in enumerate(pitch):
            self.add(kind,beat-(len(pitch)-j)*delay,p,1.82,level*(.441+.519*(j+1)/len(pitch)),pan)

    def chant(self,index,bar):
        root=ROOT/'SourceAssets/Audio/Visitors'
        take=f'VO_C{index:03d}.wav'
        src=root/take
        expected=data(ROOT/'Design/Voices/chants.json')[index-1]
        assert expected['wav']==sha(src)
        x,sr=sf.read(src,dtype='float32')
        x=filt(signal.resample_poly(x,4,3),1990.)
        x=x/rms(x)
        assert sr==24000
        u=np.arange(len(x))
        for j,(detune,lag,pan,g) in enumerate([
                (-2.41,.044,-.01,1.),(-2.66,.112,.24,.67),(-2.21,.173,-.36,.63),
                (-2.73,.216,-.55,.37),(-2.37,.33,.59,.26)]):
            p=np.arange(0.,len(x),2**(detune/12.))
            p+=np.sin(p*.000137+j)*55.
            layer=envelope(np.interp(p,u,x).astype('f'),.28,.37)
            self.place(layer,self.meter*bar*self.sec+lag,pan,.311*g,self.voices)

    def export(self):
        noise=self.rng
        mix=self.dry+self.send*room(self.dry,self.tail,.024,noise)
        if self.voices is not None:
            pad=room(self.voices,4.83,.091,noise)
            mix+=.218*pad+.16*self.voices
        mix=circulating_filter(mix.T,42.,'highpass').T
        # A stereo linked soft knee leaves individual attacks intact. A single
        # per-loop gain preserves crescendos and the long ceremonial pauses.
        pre=float(rms(mix))
        y=.759*np.tanh(mix*(gain(-20.6)/(.759*pre)))
        peak=float(abs(y).max())
        step=self.span//(self.bars*2)
        levels=np.array([float(rms(y[i*step:i*step+step])) for i in range(2*self.bars)])
        seam=abs(y[0]-y[-1]).max()
        assert np.isfinite(y).all() and peak<.8 and seam<.096,(self.title,seam,peak)
        OUT.mkdir(parents=True,exist_ok=True)
        name='SW_'+self.title+'.wav'
        dest=OUT/name
        sf.write(dest,y,RATE,subtype='PCM_16')
        print(self.title,round(self.span/RATE,3),'s',self.order,'notes',round(20*math.log10(rms(y)),2),'dB',
              'peak',round(peak,3),'levels',np.round(20*np.log10(np.maximum(1.e-6,np.percentile(levels,[0,10,50,90,100]))),1),
              'join',round(float(seam),6),flush=True)
        return dict(name=self.title,file=name,meter=self.meter,bpm=self.bpm,bars=self.bars,
                    notes=self.order,samples=self.span,rate=RATE,sha256=sha(dest))


def render(works):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--fetch',action='store_true')
    p.add_argument('--verify',action='store_true')
    p.add_argument('--select',nargs='+',choices=list(works))
    args=p.parse_args()
    if args.fetch:fetch()
    if args.verify:
        clips=data(TRACKS)
        assert list(works)==[e['name'] for e in clips]
        for e in clips:
            out=OUT/e['file']
            z=sf.info(out)
            assert z.frames==e['samples'] and z.samplerate==RATE and z.channels==2 and sha(out)==e['sha256']
        print('Verified',len(clips),'complete masters')
        return
    table=[]
    for title,score in works.items():
        if args.select and title not in args.select:continue
        track=score()
        assert title==track.title
        table.append(track.export())
        del track
    if args.select:return
    ledger=data(BANK/'Sources.json') if (BANK/'Sources.json').exists() else data(SOURCES)['files']
    needed=[r for r in ledger if r['file'] in RACK]
    assert set(r['file'] for r in needed)==RACK
    for r in needed:assert sha(BANK/r['file'])==r['sha256']
    store(SOURCES,dict(
        license='CC0-1.0',
        notes='Single-note sources only. See Design/EastWind.md for credits and editing.',
        files=needed))
    store(TRACKS,table)
    print(len(needed),'source files,',sum(e['samples'] for e in table)/RATE,'seconds')
