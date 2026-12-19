"""The sound heard across a single mill bay. Mono stems for a 3D point source,
with the timber and water on separate height planes in the actual world.
"""
from rain_sound import read, FS, band, unit, sf, sig, np, lap, hashlib

def repitch(x,k):
    return sig.resample_poly(x,100,round(k*100))
def tail(x,ms=19):
    y=x.copy()
    n=min(int(ms*.001*FS),len(x)//2)
    y[:n]*=np.linspace(0,1,n)
    y[-n:]*=np.linspace(1,0,n)
    return y

def design(meta,dest):
    rng=np.random.default_rng(2711093)
    stems=['Race','SluiceUp','SluiceDown']+['Axle'+str(i+1) for i in range(4)]
    file=lambda k:dest/('S_'+k+'.wav')
    if not all(file(k).exists() for k in stems):return
    take={n:read(file(n)) for n in stems+['Canal','Gangway','Oar1','Oar2','Oar3','Oar4']}
    rows={k['name']:k for k in meta}
    def cut(n,a,b,p=1.):
        return tail(repitch(take[n][round(FS*a):round(FS*b)],p),13)
    def save(name,x,level,others):
        r=rows[name]
        # Saturate only the strongest transients. A point source has no stereo width here.
        z=.79*np.tanh(x/np.std(x)*level/.79)
        sf.write(file(name),z,FS,subtype='PCM_16')
        r['fieldGain']=r.pop('gain')
        r.update(sha256=hashlib.sha256(file(name).read_bytes()).hexdigest(),channels=1,
                 mix='watermill_sound.design',layers=others,peak=float(np.max(abs(z))),
                 rms=float(np.std(z)),length=len(z)/FS)
    def room(x):
        # Paired posts and low stone returns, then a soft broken reflection off the canal wall.
        k=np.zeros(round(FS*.479))
        for t,g in [(.009,.261),(.016,.198),(.031,.127),(.042,.089)]:
            k[round(FS*t)]=g
        t=np.arange(len(k))/FS
        k+=rng.normal(size=len(k))*.009*np.exp(-t*14)*(1.-np.exp(-96*t))
        wet=sig.fftconvolve(x,k)
        return np.pad(x,(0,len(k)-1))+.88*band(wet,113,2180)
    def place(acc,sound,sec,gain):
        i=round(sec*FS);n=min(len(acc)-i,len(sound))
        acc[i:i+n]+=sound[:n]*(gain/np.std(sound))

    # Interleaved lapping, descending ripples and water breaking against the race.
    x=rng.normal(size=22*FS)
    swell=unit(sig.sosfilt(sig.butter(2,1.027,fs=FS,output='sos'),rng.normal(size=len(x))))
    noise=unit(band(x,71,429))*.624+unit(band(x,519,1638))*.441+unit(band(x,2023,5359))*.243
    flow=noise*(.987+.083*swell)
    for k,p in enumerate((.479,.618,.843)):
        y=unit(band(repitch(take['Race'],p),149,2140))
        flow+=np.roll(np.resize(y,len(flow)),FS*(3*k+1))*(.229-k*.035)
    for k in range(4):
        y=unit(repitch(take['Canal'],.61+k*.124))
        flow+=np.roll(np.resize(y,len(flow)),FS*(2*k+1))*.398
    race=lap(flow[:,None],20*FS).ravel()
    save('Race',race,.081,['Canal','modulated filtered noise'])
    # Short sounds synchronized to axle rotation, no mechanical metronome at low speed.
    for k in range(4):
        key='Axle'+str(k+1)
        fx=np.zeros(round(.921*FS))
        a=[.501,.66,.916,.777][k]
        rub=cut('SluiceUp',a,a+.433,[.686,.874,.915,.782][k])
        grain=cut(key,*[(.163,.337,.78),(.057,.344,.724),(.017,.387,.632),(.0,.371,1.191)][k])
        bead=band(cut('Oar'+str(k+1),.01,.832,.883),144,3810)
        place(fx,rub,.011,.353)
        place(fx,grain,.126,.104 if k==2 else .161)
        place(fx,bead,.039,.319)
        place(fx,band(race[FS*k:FS*(k+1)],112,970)*np.hanning(FS),0,.131)
        save(key,room(tail(fx,84)),[.038,.041,.036,.043][k],
             ['SluiceUp','Oar'+str(k+1),'Race'])
    # Start pulley as the latch commits, with the gate settling at 1.92 s.
    for i,name in enumerate(('SluiceUp','SluiceDown')):
        a=np.zeros(round(2.21*FS))
        place(a,cut('SluiceUp',1.416,1.647,1.-.122*i),.012,.171)
        place(a,cut('SluiceUp',.331,1.42,.672+.132*i),.164,.623)
        place(a,band(cut('SluiceDown',.0,.877,.612+.031*i),83,1201),.23,.332+.191*i)
        place(a,cut('Gangway',.34,.904,.903),1.545,.174)
        place(a,cut('SluiceDown',1.372,2.091,.762),1.547,.122+.085*i)
        save(name,room(tail(a,56)),.065,['Gangway','SluiceUp' if i else 'SluiceDown'])
