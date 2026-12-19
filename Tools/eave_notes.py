"""Modal synthesis for three different bronze bells. Each stroke starts on frame zero.
Store four close variants for each tower. The tails include a faint second tap.
"""
from sow_sound import ROOT,OUT,HZ,np,signal,sf,json,hashlib
from scipy.signal import fftconvolve

EAVES=[('MoonChime',783.99,.92),('ReedChime',587.33,1.07),('CloudChime',440.,1.28)]

def take(freq,tail,who,k):
    rng=np.random.default_rng(83762+31*who+k)
    t=np.arange(round(HZ*4.56))/HZ
    y=np.zeros_like(t)
    ratios=[.492,1,1.221,1.484,1.995,2.668,3.082,3.817,4.44,5.01,5.61,6.313,7.724]
    weights=[.206,.576,.238,.308,.62,.153,.197,.157,.121,.092,.064,.047,.034]
    beats=rng.uniform(.71,2.42,len(ratios))
    bright=.76+rng.uniform(-.173,.319)
    f0=freq*rng.uniform(.9974,1.0028)
    for start,gain in [(0.,.82),(.34+rng.uniform(.0,.21),.21),(.871+rng.uniform(-.17,.15),.067)]:
        x=(t-start).clip(0,None)
        envelope=-np.expm1(-x/.00141)
        for i,(r,a) in enumerate(zip(ratios,weights)):
            chroma=(1.+.0017*np.sin(i*1.72+who)) if i!=1 else 1.
            f=r*f0*chroma
            excitation=gain*a*(bright if i>5 else 1.)*rng.uniform(.83,1.061)
            ring=tail/(.746+.463*r+.193*r*r)
            decay=np.exp(-x/ring)
            phase=rng.uniform(-1.,.3)
            y+=excitation*envelope*decay*(np.sin(2*np.pi*f*x+phase)+.54*np.sin(2*np.pi*(f+beats[i])*x+phase))
        tap=signal.sosfilt(signal.butter(2,[860.,9700.],fs=HZ,btype='bandpass',output='sos'),rng.standard_normal(len(x)))
        y+=gain*.123*tap*np.exp(-x/.0056)*envelope
    # Gallery posts, courtyard walls and one diffuse reflection from the lane.
    ir=np.zeros_like(t)
    for offset,level in ((.013,.2),(.027,.161),(.045,-.12),(.153,.068),(.21,-.043)):
        ir[int(offset*HZ)]=level
    ir+=.0037*rng.standard_normal(len(t))*np.exp(-t/.281)*(t>.024)
    y+=fftconvolve(y,ir)[:len(y)]
    y*=np.clip((t[-1]-t)/.42,0.,1.)**2
    return .81*y/np.max(np.abs(y))

def main():
    ledger=OUT.parent/'field_manifest.json'
    source='Tools/eave_notes.py'
    rows=[r for r in json.loads(ledger.read_text(encoding='utf8')) if r['source']!=source]
    proof=[]
    for which,(key,pitch,decay) in enumerate(EAVES):
        for k in range(4):
            name=key+str(k+1)
            samples=take(pitch,decay,which,k)
            path=OUT/('S_'+name+'.wav')
            sf.write(path,samples,HZ,subtype='PCM_16')
            rows.append(dict(name=name,channels=1,frequency=HZ,source=source,loop=False,
                length=len(samples)/HZ,sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
            if k==0:proof.append(samples[:2*HZ]*np.clip(np.arange(2*HZ)[::-1]/4300.,0.,1.))
    assert len(rows)==len({r['name'] for r in rows})
    ledger.write_text(json.dumps(rows,indent=1,ensure_ascii=False),encoding='utf8')
    sf.write(ROOT/'QA/NightHeron/ThreeBells.wav',np.concatenate(proof),HZ)

if __name__=='__main__':main()
