"""Sole of coir, a wooden handle on the bench, and a damp print peeling.
Procedural friction and short resonances. No external recordings."""
from sow_sound import ROOT, OUT, HZ, np, signal, sf, json, hashlib

def sample(key,index):
    rng=np.random.default_rng((1+index)*5737+['Burnish','PaperPull','Handle'].index(key)*32)
    U=rng.uniform
    n=int(dict(Burnish=1.012,PaperPull=1.295,Handle=.346)[key]*HZ)
    x=np.arange(n)/HZ
    def band(lo,hi):
        a=signal.butter(2,(lo,hi),'band',fs=HZ,output='sos')
        y=signal.sosfilt(a,rng.normal(size=n))
        return y/y.std()
    def env(when,tail=.01,start=.001):
        t=np.maximum(.0,x-when)
        return (1.-np.exp(-t/start))*np.exp(-t/tail)
    silk=band(2540,11240)
    grain=band(812,3048)
    palm=band(227,889)
    body=band(112,358)
    y=np.zeros(n)
    def tap(at,strength):
        nonlocal y
        y+=strength*env(at,.008,.0004)*(.53*body+.26*grain+.098*silk)
        for i,f in enumerate([163,274,417,564,862,1439,3318]):
            y+=strength*(.5/(1+i)**.754)*np.sin(np.pi*2.*U(.971,1.039)*f*(x-at))*env(at,.041-.004*i,.00051)
    if key=='Handle':
        tap(.014,1.)
        tap(U(.033,.045),U(.064,.191))
        y+=.093*(grain+.4*silk)*env(.013,.053)
    else:
        paper=key=='PaperPull'
        if not paper:tap(.009,.278)
        loc=.519 if paper else .418
        drive=np.clip(1.-np.abs(x-loc)/(loc-.001),0,1)**(.816 if paper else .628)
        # Tiny fibres catch as the speed rises, then follow a slower
        # deceleration along the unprinted margin.
        y+=drive*((.048 if paper else .196)*palm+.127*grain+(.083 if paper else .046)*silk)
        y*=1.+.109*band(4,21)+.047*band(53,81)
        for j in range(161 if paper else 552):
            when=U(.0,loc*2.)
            s=drive[int(when*HZ)]
            decay=U(.0033,.016) if paper else U(.0008,.009)
            y+=U(.011,.064)*s*env(when,decay,.00015)*(grain+.51*silk)
        if paper:
            for i in range(14):
                at=U(.12,.81)
                y+=U(.09,.27)*env(at,.022,.004)*(grain+.62*silk+.43*palm)
            y+=.056*(grain+.45*silk)*env(.925,.073,.021)
        else:
            y+=body*env(.01,.043)*.106+palm*env(.744,.062,.016)*.089
    for gain,sec in [( .102,.017),(.074,.031),(.061,.069),(.044,.122)]:
        d=int(HZ*sec)
        y[d:]+=y[:-d]*gain
    y*=np.clip((x[-1]-x)/.044,0.,1.)
    return .76*y/np.max(np.abs(y))

def export():
    file=OUT.parent/'field_manifest.json'
    source='Tools/press_sound.py'
    table=[q for q in json.loads(file.read_text(encoding='utf-8')) if q.get('source')!=source]
    reel=[]
    for key in ['Handle','Burnish','PaperPull']:
        for i in range(4):
            y=sample(key,i)
            name=key+str(i+1)
            path=OUT/('S_'+name+'.wav')
            sf.write(path,y,HZ,subtype='PCM_16')
            digest=hashlib.sha256(path.read_bytes()).hexdigest()
            table.append(dict(name=name,source=source,loop=False,length=round(len(y)/HZ,6),channels=1,frequency=HZ,sha256=digest))
            if i==0:reel.extend([y,np.zeros(int(.08*HZ))])
    file.write_text(json.dumps(table,ensure_ascii=False,indent=1),encoding='utf-8')
    sf.write(ROOT/'QA/Stride/Coir.wav',np.concatenate(reel),HZ)
    print('four takes each of handle, rubbing, peel',HZ)
if __name__=='__main__':export()
