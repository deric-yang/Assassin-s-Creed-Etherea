"""Acoustic miniature studies. Noise, coupled modes and impulses only.
The rack opens on the breath, at the same timestamps as RiverBreeze.cpp.
"""
from sow_sound import ROOT, OUT, HZ, np, signal, sf, json, hashlib
from math import pi
DURATION={'SilkPuff':1.013,'PaperSpoke':2.987,'SilkJunk':2.021,'SpringLeaf':1.771,'KnottedBells':3.037}
LEVEL=[.201,.193,.236,.226,.172]

def sample(key,i):
    index=list(DURATION).index(key)
    rng=np.random.default_rng(382+index*4384+i*211)
    u=rng.uniform
    length=DURATION[key]
    t=np.arange(int(HZ*length))/HZ
    y=np.zeros_like(t)
    def colour(low,high):
        q=signal.sosfilt(signal.butter(2,(low,high),'bandpass',fs=HZ,output='sos'),rng.standard_normal(t.size))
        return q/q.std()
    def env(a,b,rise=.001):
        dt=np.maximum(0.,t-a)
        return (1.-np.exp(-dt/rise))*np.exp(-dt/b)
    def bump(a,b):
        return np.exp(-((t-a)/b)**2)
    def ring(a,hz,amp,damping,spectrum=(1.,1.476,2.417,3.374),r=.001):
        for j,f in enumerate(spectrum):
            y[:]+=amp*(.47**j)*env(a,damping/(1.+.25*j),r)*np.sin((2*pi*hz*f)*(t-a))
    def drift(a):
        return signal.sosfilt(signal.butter(2,a,'lowpass',fs=HZ,output='sos'),rng.standard_normal(t.size))*np.sqrt(HZ/(2*a))
    w,p,g,d=colour(88,472),colour(481,1072),colour(1711,5421),colour(5788,11067)
    jitter=1.+.107*drift(31)
    base=u(.951,1.056)
    if index==0:
        # Warm exhalation, with a pitched cavity instead of a pitched note.
        h=u(.292,.389)
        a=(.73*bump(h,.211)+.43*bump(.221,.098))*(1.-np.exp(-t/.086))
        y+=(.68*colour(677,1667)+.279*p+.147*g+.184*w+.041*d)*a*jitter
        y+=.216*colour(1683*base,1869*base)*bump(h+.069,.133)
        y+=.149*colour(889,1297)*bump(.145,.078)
    elif index==1:
        # Six folds of paper move past the bamboo spindle. Accelerated
        # interval law is the inverse of the cubic angular position.
        for n in range(26):
            at=2.876*(1.-(1.-min(.999,n*60./1550.))**(1./3.))+.041
            y+=u(.71,1.)*env(at,.019+at*.009,.00197)*(.24*g+.099*d+.347*p+.11*w)
            if n%3==1:ring(at,973*base,.494,.046,(1.,2.716,3.91))
        y+=.129*g*jitter*bump(.644,.514)
        for a,f in [(1.113,2235),(1.467,2969),(2.169,2235)]:
            ring(a,base*f,.123,.191,(1.,1.803,2.433,3.71))
    elif index==2:
        # Sailing battens lift one after the other. Loose lengths snap taut.
        for j in range(7):
            a=.205+j*.137+u(-.018,.018)
            y+=env(a,.079,.012)*(.343*p+.162*g+.631*w+.026*d)*jitter
            ring(a+.077,base*(548+j*33),.203,.049,(1.,1.551,2.677))
        y+=.164*colour(1009,3681)*bump(.822,.244)
        y+=.073*colour(153,586)*bump(1.329,.281)
        for j in range(4):
            a=u(1.082,1.69)
            ring(a,u(910,1826),.088,.057,(1.,1.514),.011)
    elif index==3:
        for j in range(53):
            a=u(.15,1.121)
            y+=env(a,u(.011,.038),.002)*u(.177,.556)*(.377*d+.871*g+.45*p)
        y+=bump(.673,.228)*.255*colour(323,1816)*jitter
        for t0 in (.451,.746,1.034):
            y+=env(t0,.039)*(.806*p+.588*g+.594*w)
            ring(t0,391*base,.763,.034,(1.,1.784,2.346))
        y+=.121*colour(4306,8031)*bump(1.273,.057)
    else:
        # A woven head rocks once. Tiny pea bell, wood rim and silk tassel.
        for a,amp in [(.272,.92),(.659,.52),(1.05,.71),(1.481,.388),(1.628,.641),(2.548,.349)]:
            y+=amp*env(a,.042,.003)*(.25*p+.17*g+.19*w)
            ring(a,823*base,amp*.334,.026,(1.,2.145,3.25))
            ring(a+.015,2312*base,amp*.255,.181,(1.,1.38,2.117,2.767))
            ring(a+.024,1768*base,amp*.285,.106,(1.,1.472,2.8,3.033))
        y+=.044*colour(2805,7988)*bump(.655,.482)*jitter
    y*=np.clip(t/.009,0,1)*np.clip((length-t)/.033,0,1)
    return .742*y/abs(y).max()

def export():
    ledger=OUT.parent/'field_manifest.json'
    source='Tools/breeze_sound.py'
    rows=[v for v in json.loads(ledger.read_text(encoding='utf8')) if v['source']!=source]
    listen=[]
    for j,key in enumerate(DURATION):
        for i in range(4):
            y=sample(key,i)
            path=OUT/f'S_{key}{i+1}.wav'
            sf.write(path,y,HZ,subtype='PCM_16')
            rows.append(dict(name=key+str(i+1),source=source,loop=False,length=round(len(y)/HZ,6),
                channels=1,frequency=HZ,sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
            if i==0:
                if j==0:air=y*LEVEL[0]
                else:
                    mix=y*LEVEL[j]
                    mix[:len(air)]+=air
                    listen.extend((mix*3.2,np.zeros(int(.03*HZ))))
    ledger.write_text(json.dumps(rows,ensure_ascii=False,indent=1),encoding='utf8')
    assert max(np.abs(np.concatenate(listen)))<.99
    sf.write(ROOT/'QA/Kin/WishSounds.wav',np.concatenate(listen),HZ)
    print('4 variants each',', '.join(DURATION),HZ,round(sum(DURATION.values())*4,3))
if __name__=='__main__':export()
