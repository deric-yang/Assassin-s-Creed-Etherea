"""Original short metal slides, bamboo fortune sticks and a hanging temple bell."""
from sow_sound import ROOT, OUT, HZ, np, signal, sf, json, hashlib
SOURCE='Tools/eaves_audio.py'

def cast(family,number):
    r=np.random.default_rng(2110+number+sum(ord(c) for c in family)*13)
    is_bell=family=='ShrineBell'
    is_stalk=family=='Fortune'
    is_cloth=family=='Rustle'
    closing=family=='FoldBlade'
    life=4.56 if is_bell else .842 if is_stalk else .53
    t=np.arange(int(HZ*life))/HZ
    y=np.zeros_like(t)
    def noise(a,b):
        n=signal.sosfilt(signal.butter(2,[a,b],fs=HZ,btype='bandpass',output='sos'),r.standard_normal(len(t)))
        return n/n.std()
    def hit(at,decay):
        u=np.maximum(0.,t-at)
        return (1.-np.exp(-u/.00068))*np.exp(-u/decay)
    def ring(at,hz,decay,gain):
        f=hz*r.uniform(.99,1.01)
        return gain*np.sin(2*np.pi*f*(t-at))*hit(at,decay)
    if is_cloth:
        y=noise(320,1900)*hit(.008,.085)*.29+noise(1420,6100)*hit(.045,.077)*.11
    elif is_bell:
        for f,w,d in [(141.,.88,1.6),(213.,.34,1.93),(324.,.55,1.65),(398.,.38,1.07),(603.,.28,1.49),(915.,.18,.81),(1141.,.15,.67)]:
            y+=ring(.016,f,d,w)+ring(.015,f+1.91,d,.51*w)
        y+=noise(82,720)*hit(.01,.042)*.52
    elif is_stalk:
        for at in (.016,.225,.43,.647):
            for j in range(10):
                when=at+r.uniform(.0,.091)
                y+=ring(when,r.uniform(730.,1510.),.023,.25)+noise(376.,4200.)*hit(when,.009)*.16
    elif family=='HeelSet':
        # Boot compressing a wet bank. No breaking-water crash, ping or
        # clipped transient. The existing shore sample provides the grit.
        sink=r.uniform(.88,1.11)
        y+=noise(61.,172.)*hit(.012,.038)*.29
        y+=noise(212.,665.)*hit(.006,.022)*.37
        y+=noise(554.,1442.)*hit(.021,.052)*.102
        y+=noise(164.,570.)*hit(.054,.065)*.097
        hz=(72+73*np.exp(-t/.032))*sink
        y+=np.sin(2*np.pi*np.cumsum(hz/HZ))*hit(.008,.069)*.58
        y+=ring(.039,84.,.068,.22)
    else:
        # Thumb latch, short slide against a leather-lined guide, hard
        # stop in a steel housing. The return catches on a muted detent.
        at=.147 if closing else .112
        u=np.clip((t-.004)/at,0.,1.)
        vel=np.sin(u*np.pi)**.71
        y+=vel*(noise(2370,8800)*.211+noise(524,3140)*.127+noise(170,540)*.056)
        y+=vel*.056*np.sin(6.283*np.cumsum((1324+1732*(1.-u if closing else u))/HZ))
        y+=noise(744.,4336.)*hit(.002,.014)*.29
        y+=ring(.004,1491.,.016,.137)
        for k in [at,at+(.021 if closing else .015)]:
            g=1. if k==at else .36
            y+=noise(1607,7120)*hit(k,.008)*g*.55
            y+=noise(156,918)*hit(k,.016)*g*.58
            for f,d,m in [(271,.017,.44),(746,.015,.17),(2362,.026,.097),(4181,.047,.074),(6211,.037,.033)]:
                y+=ring(k,f*(.814 if closing else 1.),d,m*g)
    y*=np.clip((life-t)/(.58 if is_bell else .029),0,1)
    return np.tanh(y*(.119 if is_bell else .089)/y.std())*.79

if __name__=='__main__':
    f=OUT.parent/'field_manifest.json'
    meta=[d for d in json.loads(f.read_text('utf8')) if d.get('source')!=SOURCE]
    for name in ('SpringBlade','FoldBlade','Fortune','ShrineBell','Rustle','HeelSet'):
        for index in range(1,5):
            key=name+str(index)
            y=cast(name,index)
            path=OUT/('S_'+key+'.wav')
            sf.write(path,y,HZ,subtype='PCM_16')
            meta.append(dict(name=key,channels=1,frequency=HZ,source=SOURCE,loop=False,
                             length=len(y)/HZ,sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
    f.write_text(json.dumps(meta,indent=1,ensure_ascii=False),encoding='utf8')
