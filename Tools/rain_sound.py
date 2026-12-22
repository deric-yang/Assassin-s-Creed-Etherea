"""Local stereo scene construction for the continuous drizzle and the market.

Source recordings are untouched. Use ambience.py bake to rebuild all five
from their original mono recordings and the recorded resident lines.
"""
import hashlib
import numpy as np
import scipy.signal as sig
import soundfile as sf

FS=32000

def unit(x):
    return x/max(1e-9,np.std(x))

def band(x,lo,hi):
    f=sig.butter(3,(lo,hi),btype='bandpass',fs=FS,output='sos')
    return sig.sosfilt(f,x,axis=0)

def lap(x,n):
    # The two sides of the seam are successive frames of the same recording.
    m=len(x)-n
    r=np.linspace(0,np.pi*.5,m)[:,None]
    return np.vstack([x[n:]*np.cos(r)+x[:m]*np.sin(r),x[m:n]])

def pan(p):
    return np.sqrt([1-p,1+p])

def read(path):
    x,s=sf.read(path)
    assert s==FS and x.ndim==1
    return x

def rain(rng,src,size,ledge=False):
    """Fine distant rain and slightly larger splatters at the drip line."""
    n=size+FS
    t=np.arange(n)[:,None]/FS
    x=np.zeros((n,2))
    swell=.89+.12*np.sin(.61*t)+.076*np.cos(1.555*t)+.097*np.cos(.227*t)
    # Distant wash. Tiny differences between channels instead of alternating samples.
    for lo,hi,w in [(58,218,.179),(199,697,.46),(476,1481,.523),
                  (1430,3180,.37),(3100,8770,.302),(8080,14400,.137)]:
        u=rng.normal(size=(n,2))+.81*rng.normal(size=(n,1))
        x+=w*unit(band(u,lo,hi))
    x*=swell*(.229 if ledge else .743)
    # Retain the changing density of the recording. Its individual drops
    # were in deep liquid. Use their timing, not their pitched plop, on tile.
    src_sq=np.maximum(0, sig.sosfilt(sig.butter(2,4.,fs=FS,output='sos'),src*src))
    shade=np.clip(np.sqrt(src_sq)/max(1e-9,np.std(src)),.1,2.41)
    weather=np.resize(shade,n)
    x*=.903+.103*weather[:,None]
    # Inside the awning a muted scatter of nearby impacts arrives from
    # above and from the opposite wall. Their tails need not rise in pitch.
    dur=np.arange(int(.114*FS))/FS
    # Each impact is a brief spatter, a damped ring, then an irregular reflection.
    for k in range(round((53 if ledge else 310)*n/FS)):
        i=rng.integers(0,n-len(dur)-941)
        pitch=rng.uniform(623,1644)*(1 if ledge else 1.38)
        d=rng.uniform(.003,.0121)*(1 if ledge else .58)
        z=dur/d
        env=(1-np.exp(-17*z))*np.exp(-z)
        phase=2*np.pi*pitch*dur
        hit=(np.sin(phase)+.42*np.sin(phase*1.491)+.28*np.sin(phase*2.179))
        fuzz=rng.normal(size=len(dur))
        grain=.38*fuzz+.38*np.roll(fuzz,1)+.18*np.roll(fuzz,2)+.06*np.roll(fuzz,3)
        splash=env*(.82*grain+.18*fuzz+rng.uniform(.034,.28)*hit)
        amp=(rng.random()**3+.091)*rng.uniform(.477,1.883)
        amp*=.645+.244*weather[i]
        p=rng.uniform(-.93,.93)
        x[i:i+len(z)]+=amp*splash[:,None]*pan(p)
        j=i+rng.integers(197,940)
        x[j:j+len(z)]+=.14*amp*splash[:,None]*pan(-p*.73)
    for k,p in enumerate([-.63,.15,.81]):
        y=np.resize(np.roll(src,int(k*FS*3.623)),n)
        flecks=unit(band(y,7590,14110))
        x+=np.tanh(.71*flecks)[:,None]*pan(p)*(.075 if ledge else .038)
    if ledge:
        # One narrow line of runoff to either side of the listener.
        drip=np.random.default_rng(482923)
        for k in range(int(n/FS*6.3)):
            i=drip.integers(0,n-len(dur)-737)
            s=dur/drip.uniform(.003,.0085)
            a=drip.normal(size=len(dur))
            body=(.51*a+.29*np.roll(a,1)+.20*np.roll(a,2))
            theta=2*np.pi*drip.uniform(352.,822.)*dur
            wood=.295*np.sin(theta)+.142*np.sin(theta*2.87)+.092*np.sin(theta*1.4)
            tap=np.exp(-s)*(1.-np.exp(-s*8.))*(body+.58*wood)
            gain=drip.uniform(.46,1.19)*(.623+.36*weather[i])
            p=drip.uniform(.34,.84)*(1 if k%2 else -1)
            x[i:i+len(tap)]+=gain*tap[:,None]*pan(p)
            j=i+drip.integers(182,736)
            x[j:j+len(tap)]+=.37*gain*tap[:,None]*pan(p*.93)
    x=band(x,68,11180 if ledge else 12840)
    return lap(x,size)

def market(rng,lines,size):
    """Soft, diffuse speech from the local cast with no isolated calls."""
    n=size+FS*2
    x=np.zeros((n,2))
    for j in range(14):
        ear=pan(rng.uniform(-.88,.88))
        y=np.zeros(n+FS*8)
        i=rng.integers(0,FS*4)
        while i<n+FS*4:
            a=read(lines[rng.integers(0,len(lines))])
            a=sig.resample_poly(a,rng.integers(92,113),100)
            count=min(len(a),len(y)-i)
            y[i:i+count]+=a[:count]*rng.uniform(.56,1.17)
            i+=len(a)+rng.integers(80,FS)
        x+=band(y[FS*4:n+FS*4],rng.uniform(125,310),rng.uniform(870,2270))[:,None]*ear
    # Neutral early reflections and a short brick courtyard tail.
    z=np.arange(int(.61*FS))/FS
    k=band(rng.normal(size=(len(z),2)),150,2300)
    k*=((1-np.exp(-127*z))*np.exp(-12.4*z))[:,None]
    k/=np.sqrt(np.sum(k*k,axis=0))
    r=sig.fftconvolve(x,k,axes=0)[:n]
    return lap(.41*x+r,size)

def runnel(rng,src,size,timber):
    n=size+FS
    x=np.zeros((n,2))
    for j,p in enumerate([-.68,.71,-.04]):
        a=sig.resample_poly(src,[119,92,102][j],100)
        y=np.resize(np.roll(a,int([2.1,7.2,10.41][j]*FS)),n)
        x+=band(y,62,9100 if not timber else 4300)[:,None]*pan(p)*[1,.83,.39][j]
    return lap(x,size)

def design(meta,dest):
    rng=np.random.default_rng(782151)
    lines=sorted(dest/('VO_B%02d.wav'%k) for k in range(1,117))
    assert len(lines)==116
    close=read(dest/'S_RoofRain.wav')
    for row in meta:
        if not row['loop']:continue
        name=row['name']
        if name=='Race':
            row['channels']=1
            row['mix']='point source behind the wheel'
            continue
        file=dest/('S_'+name+'.wav')
        src=read(file)
        row['fieldGain']=row.pop('gain')
        row['fieldSeconds']=row['length']
        if name=='RoofRain':
            x=rain(rng,close,FS*31)
            level=.072
        elif name=='Market':
            x=market(rng,lines,FS*39)
            row['unusedRecording']=row.pop('source')
            row['source']='SourceAssets/Audio/Prepared/VO_B01..B116.wav'
            level=.062
        elif name=='Eaves':
            x=unit(rain(np.random.default_rng(571523),close,FS*27,True))
            bell=band(src,820,7030)
            for t,p,f in [(2.5,-.51,1.11),(19.6,.64,.934)]:
                start=int(FS*t)
                a=sig.resample_poly(bell,int(100*f),100)[:FS*4]
                z=np.arange(len(a))/FS
                x[start:start+len(a)]+=(unit(a)*.34*(1-np.exp(-z*8))*np.exp(-.89*z))[:,None]*pan(p)
            row['water']='SourceAssets/Audio/Field/RoofRain.mp3'
            level=.047
        else:
            x=runnel(rng,src,FS*(23 if name=='Canal' else 29),name=='Rigging')
            level=.077 if name=='Canal' else .057
        y=.91*np.tanh(unit(x)*(level/.91))
        assert np.isfinite(y).all()
        sf.write(file,y,FS,subtype='PCM_16')
        row.update(sha256=hashlib.sha256(file.read_bytes()).hexdigest(),channels=2,
                   mix='rain_sound.design',peak=float(np.max(abs(y))),rms=float(np.std(y)),
                   correlation=float(np.corrcoef(y.T)[0,1]),length=len(y)/FS)
