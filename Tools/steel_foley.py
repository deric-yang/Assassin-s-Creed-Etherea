"""Synthesise new contact sounds and prepare the Mandarin street warnings.
The four takes of a family share a transient time, not a random leading pad.
"""
from sow_sound import ROOT,OUT,HZ,np,signal,sf,json,hashlib
from pathlib import Path
import csv
import argparse
KEYS=['Bare','Pack','Rise','Turn','Drop','Porcelain','Timber','Chip','Shear','Loam','Shoal','Rein','Hoof','Brace','Ford','Handles']
def generate(key,k):
    r=np.random.default_rng(92299+k+KEYS.index(key)*14711)
    def dur():
        if key in ('Rise','Turn','Drop'):return .498
        if key=='Bare':return .829
        if key=='Porcelain':return 1.52
        if key in ('Loam','Hoof'):return .294
        if key=='Ford':return .965
        if key=='Rein':return 1.276
        return .633
    x=np.arange(round(HZ*dur()))/HZ
    y=np.zeros_like(x);TAU=np.pi*2
    def noise(a=130,b=16000):
        z=signal.sosfilt(signal.butter(2,[a,b],fs=HZ,btype='bandpass',output='sos'),r.standard_normal(len(x)))
        return z/(z.std()+.0001)
    def bell(t,w):
        return np.exp(-((x-t)/w)**2)
    def decay(t,b,s=.0006):
        a=np.maximum(0.,x-t)
        return (1.-np.exp(-a/s))*np.exp(-a/b)
    def strike(t,f,life,gain,*modes):
        u=x-t
        for i,m in enumerate(modes):
            freq=f*m*r.uniform(.984,1.016)
            if freq>15900.:continue
            sine=np.sin(TAU*freq*(u+.000812*(1.-np.exp(-np.maximum(0,u)/.022)))+r.random()*2.)
            y[:]+=sine*decay(t,life/(1.+i*.37))*gain/(1.+i*.31)
    air=noise(1600,6887);steam=noise(4273,13374);rustle=noise(491,1947)
    soil=noise(93,347)
    def spray(start,n,span,power=1.):
        for d in r.uniform(start,start+span,n):
            y[:]+=bell(d,r.uniform(.00064,.0041))*r.uniform(.057,.37)*power*(.7*steam+.33*rustle)
    if key in ('Rise','Turn','Drop'):
        i=KEYS.index(key)-2
        z=r.uniform(.91,1.086)
        # Reverse cut has a different pitch direction, final cut is broader.
        t0=[.082,.097,.114][i];w=[.046,.054,.073][i]
        pitch=[-1.,.8,-1.2][i]
        f=z*(1.+pitch*.48*np.tanh((x-t0)/w))
        u=TAU*np.cumsum(f)/HZ
        y+=bell(t0,w)*(soil*(.48+.19*i)+.337*rustle+.16*air+.071*steam)
        g=noise(8,53)
        y+=(.25*np.sin(216*u)+.135*np.sin(394*u))*bell(t0,w*1.1)
        y+=bell(t0-.015,.057)*(.27*air+.154*rustle)*np.sin(674*u)
        y+=.21*np.sin(u*1358)*bell(t0-.022,w)*g*.31
        y+=.192*steam*decay(t0+.004,.074,.015)
        strike(t0,.89*[1677,2036,1149][i]*z,.099,.052,1.,1.48,2.97)
    elif key in ('Bare','Pack','Brace','Handles'):
        fs={'Bare':1896,'Pack':911,'Brace':459,'Handles':273}[key]*r.uniform(.947,1.036)
        full=key=='Bare'
        shroud=key in ('Handles','Brace')
        y+=(.41*rustle+.27*air+soil*.37)*decay(.002,.054)
        y+=.183*steam*bell(.086,.064)*(.68+.231*noise(13,62))
        if full:
            y+=.12*np.sin(TAU*(1481.*x-652.*x*x))*bell(.046,.052)
            y+=.29*air*bell(.088,.056)
        for d,w in [(0.,1.),(r.uniform(.052,.109),.48),(r.uniform(.13,.201),.149)]:
            strike(d,fs,.172 if full else .037,w*.5,1.,1.083 if full else 1.58,1.866,2.807,4.947)
            strike(d,fs*.385,.044,w*.289,1.,1.755)
            y+=w*decay(d,.0074)*(rustle+.26*steam)
        if shroud:y+=soil*decay(.041,.093)*.78
    elif key=='Porcelain':
        strike(0.,r.uniform(391,489),.064,1.26,1.,2.62,3.36,5.5,6.78,7.32,8.51)
        y+=(1.04*rustle+.62*soil+.72*steam)*decay(.001,.048)
        y+=.19*steam*decay(.027,.301)
        for t in np.sort(r.uniform(.038,.487,19)):
            f=r.uniform(1681,4266);g=r.uniform(.14,.62)*np.exp(-t*1.3)
            for j in range(3):
                strike(t,f,r.uniform(.02,.097),g,1.,1.697,2.31,3.19)
                y+=g*air*decay(t,.01)
                t+=r.uniform(.061,.284)*(.67**j);g*=r.uniform(.3,.69)
    elif key in ('Timber','Chip','Shear'):
        wooden=key=='Timber';leaf=key=='Shear'
        y+=(.49*rustle+(.14 if leaf else .7)*soil+.32*air+.14*steam)*decay(.001,.053)
        if leaf:
            y+=.276*noise(1880,5169)*bell(.132,.121)*(.71+.518*noise(32,142))
            spray(.03,44,.346,1.46)
        else:
            f=r.uniform(184,259) if wooden else r.uniform(388,633)
            strike(0.,f,.065,.538,1.,1.4,2.57,4.13,7.81,8.02)
            strike(0.,f*.553,.058,.83,1.,1.906)
            if not wooden:strike(.003,2468,.163,.26,1.,1.06,1.507)
            for d in r.uniform(.017,.41,18):
                gain=.473*np.exp(-d*4.)
                y+=gain*(.6*rustle+.54*air)*decay(d,.011)
                strike(d,f*r.uniform(2.,7.3),.015,gain,1.,1.2,3.2)
    elif key in ('Loam','Hoof'):
        hoof=key=='Hoof'
        y+=(.89*soil+.25*rustle)*decay(.004,.052)
        strike(.003,r.uniform(78,128),.044,.89,1.,1.748)
        if hoof:
            strike(.009,r.uniform(325,513),.044,.76,1.,1.314,2.714,3.907)
            strike(.064,r.uniform(418,513),.028,.32,1.,2.385)
            y+=.26*air*decay(.005,.021)
        else:
            y+=noise(238,789)*.44*bell(.071,.056)
            y+=air*.254*bell(.09,.053)*(.61+.42*noise(39,141))
            spray(.037,28,.162,.87)
            y+=.32*noise(111,537)*decay(.129,.039,.029)
    elif key in ('Ford','Shoal'):
        pool=key=='Ford';t=1.46 if pool else 1.
        y+=soil*decay(.003,.108*t)+rustle*decay(.015,.106*t)
        y+=.32*air*decay(.008,.194*t,.011)*(.73+.39*noise(6,57))
        spray(.027,41,.311*t,.728)
        for start in r.uniform(.01,.354*t,34 if pool else 23):
            u=np.maximum(.0,x-start)
            wet=TAU*(u+1.7*u*u)
            y+=r.uniform(.093,.33)*np.sin(wet*r.uniform(362,2910))*decay(start,r.uniform(.008,.033),.0015)
    else:
        y+=(.42*soil+.21*rustle)*bell(.354,.341)
        for t in [.06,.312,.679,.991]:
            strike(t,r.uniform(965,1381),.102,.16,1.,2.071,2.67,4.815)
            y+=decay(t,.044)*(.55*soil+.126*air+.25*rustle)
        y+=.26*noise(169,577)*bell(.64,.261)
    y*=np.clip((x[-1]-x)/.051,0.,1.)
    y=signal.sosfilt(signal.butter(2,57,'highpass',fs=HZ,output='sos'),y)
    v=np.tanh(1.96*y/np.abs(y).max())
    # Restoring dynamics also leaves headroom for the three platform
    # guards and overlapping harness, hoof and water beds.
    if key in ('Loam','Shoal'):return soles(key,k,v)
    if key=='Ford':
        river,hz=sf.read(OUT.parent/'Field'/'Canal.mp3')
        if river.ndim>1:river=river.mean(1)
        wet=signal.resample_poly(river,HZ,hz)[(k+1)*51779:][:len(v)]
        wet=signal.sosfilt(signal.butter(2,4700,fs=HZ,output='sos'),wet)
        v=.58*signal.sosfilt(signal.butter(2,2350,fs=HZ,output='sos'),v)+.67*wet/wet.std()*decay(.004,.217,.025)
        v=np.tanh(v*.856)*np.clip((x[-1]-x)/.047,0.,1.)
    scale={'Hoof':.373,'Rein':.279,'Brace':.476,'Ford':.69,'Timber':.586,'Chip':.517,
           'Shear':.448,'Rise':.558,'Turn':.562,'Drop':.608,'Porcelain':.638}.get(key,.624)
    return scale*v
def soles(key,k,v):
    # The synthetic layer is just the low contact. Time align the wet
    # one-shot or the later leaf drag independently of that transient.
    bank='BankSoil' if key=='Loam' else 'BankWet'
    take,hz=sf.read(OUT.parent/'Field'/(bank+str(k+1)+'.mp3'))
    if take.ndim>1:take=take.mean(1)
    wav=signal.resample_poly(take,HZ,hz)
    t=np.arange(len(wav))/HZ
    start=([.004,.008,.0,.108] if key=='Loam' else [.0,.062,.018,.062])[k]
    a=int(start*HZ)
    wav=np.pad(wav[a:],(0,a))
    limit=([3461,1632,3551,2113] if key=='Loam' else [2364,3163,4197,3067])[k]
    b=signal.butter(2,[71,limit],fs=HZ,btype='bandpass',output='sos')
    wav=signal.sosfilt(b,wav)
    wav*=np.minimum(1.,t/.002)*np.exp(-np.maximum(.0,t-.092)/(.076 if key=='Loam' else .141))
    base=signal.sosfilt(signal.butter(3,534,fs=HZ,output='sos'),v)
    base=np.pad(base,(0,len(wav)-len(base)))
    low=base/(base[:4800].std()+1.e-4)
    grain=wav/(wav[:4800].std()+1.e-7)
    amount=([.684,.343,.627,.42] if key=='Loam' else [.482,.594,.669,.564])[k]
    y=amount*grain+(.92-amount*.672)*low*np.exp(-t/.123)
    y=np.tanh(.224*y/(1.e-4+y[:4800].std()))
    gain=(.074 if key=='Loam' else .086)
    return np.clip(y*(gain/y[:4800].std()),-.743,.743)*np.clip((.516-t)/.078,0.,1.)

def utter(key):
    a,h=sf.read(OUT.parent/'Cast'/(key+'.mp3'))
    if a.ndim==2:a=a.mean(1)
    a=signal.resample_poly(a,HZ,h)
    a=signal.sosfilt(signal.butter(2,76,'highpass',fs=HZ,output='sos'),a)
    ix=np.where(abs(a)>a.std()*.136)[0]
    a=a[max(ix[0]-int(HZ*.033),0):min(len(a),ix[-1]+int(.086*HZ))]
    a[-431:]*=np.linspace(1.,.0,431)
    return np.tanh(a/(a.std()*4.9))*.81
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--patrol',action='store_true',help='Prepare just the new mounted and wall sentry lines')
    patrol=parser.parse_args().patrol
    source='Tools/steel_foley.py'
    ledger=OUT.parent/'field_manifest.json'
    old=json.loads(ledger.read_text(encoding='utf-8'))
    def new_line(name):return name.startswith(('Outrider','Keep'))
    keep=[v for v in old if v.get('source')!=source or (patrol and not new_line(v['name']))]
    def save(name,y,voice=False):
        path=OUT/('S_'+name+'.wav')
        sf.write(path,y,HZ,subtype='PCM_16')
        data=dict(name=name,channels=1,frequency=HZ,source=source,loop=False,
            length=len(y)/HZ,sha256=hashlib.sha256(path.read_bytes()).hexdigest())
        if name.startswith(('Loam','Shoal')):
            field=('BankSoil' if name.startswith('Loam') else 'BankWet')+name[-1]
            data.update(performer='ElevenLabs',model='eleven_text_to_sound_v2',stem=field,script='Tools/bank_foley.py')
        if name.startswith('Ford'):data.update(stem='Canal',script='Tools/ambience.py')
        if voice:data.update(performer='ElevenLabs',model='eleven_v3',script='Design/alarm.tsv')
        keep.append(data)
    reel=[]
    for key in ([] if patrol else KEYS):
        for k in range(4):
            data=generate(key,k)
            if not k:reel.extend([data,np.zeros(int(.08*HZ))])
            save(key+str(k+1),data)
    with (ROOT/'Design/alarm.tsv').open(encoding='utf8') as f:
        rows=list(csv.DictReader(f,delimiter='|'))
    for item in rows:
        name=item['Id']
        if not patrol or new_line(name):save(name,utter(name),True)
    assert len({r['name'] for r in keep})==len(keep)
    ledger.write_text(json.dumps(keep,indent=1,ensure_ascii=False),encoding='utf-8')
    if reel:sf.write(ROOT/'QA/NightHeron/Cues.wav',np.concatenate(reel),HZ)
if __name__=='__main__':main()
