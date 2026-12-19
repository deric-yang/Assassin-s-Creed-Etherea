"""Peony Shed audio finishing at 32 kHz. Master clips and ElevenLabs receipts stay intact.

Several percussion takes contained a tonal noise bed. Keep only the very
first transient, build a damped body, and add short reflections from the boxes.
"""
from rain_sound import read,FS,band,unit,sf,sig,np,hashlib

def design(meta,dest):
    names=['PlayDrum'+str(i) for i in range(1,5)]+['WoodClap','RainBell']
    names+=['Volley'+str(i) for i in range(1,5)]+['DustKick','VolleyNet']
    row={r['name']:r for r in meta}
    if set(names)-set(row):return
    rng=np.random.default_rng(1121092)
    path=lambda k:dest/('S_'+k+'.wav')
    def space(x,damp=1.):
        t=np.arange(round(.482*FS))/FS
        k=.0063*np.exp(-15.9*t)*(1.-np.exp(-125*t))*rng.normal(size=len(t))
        for dt,s in [(.0074,.166),(.0171,.236),(.0216,-.093),(.0332,.147),(.0438,.098),(.0578,-.083),(.068,.047)]:
            k[round(dt*FS)]+=s
        k=band(k,88,6350)*damp
        k[0]+=1.
        return sig.fftconvolve(x,k)[:len(x)]
    def hit(name,lo,hi,t,decay,offset=0.,fade=.00087):
        orig=read(path(name))[round(offset*FS):]
        src=np.zeros(len(t))
        n=min(len(src),len(orig))
        src[:n]=band(orig[:n],lo,hi)
        src*=np.exp(-t/decay)*np.minimum(1,t/fade)
        return src/max(.0000001,np.max(abs(src)))
    def noise(t,lo,hi,decay,rise=.00079):
        return unit(band(rng.normal(size=len(t)),lo,hi))*np.exp(-t/decay)*np.minimum(1,t/rise)
    def modes(t,f0,parts,fall=0.,rate=.015,offset=.0):
        result=np.zeros_like(t)
        tau=2.*np.pi
        for ratio,amp,decay in parts:
            phase=f0*ratio*(t+fall*rate*(1.-np.exp(-t/rate)))
            result+=amp*np.sin(tau*phase+offset*rng.random())*np.exp(-t/decay)
        return result*np.minimum(1.,t/.00163)
    def save(k,x,rms,room=1.,notes=''):
        x=band(space(x,room),32,13219)
        x*=rms/np.std(x)
        x=.875*np.tanh(x/.875)
        n=round(FS*.087)
        x[-n:]*=np.linspace(1.,0.,n)**2
        x[:12]*=np.linspace(0,1,12)
        sf.write(path(k),x,FS,subtype='PCM_16')
        r=row[k]
        r['fieldGain']=r.pop('gain')
        r.update(channels=1,length=len(x)/FS,rms=float(np.std(x)),peak=float(max(abs(x))),
                 mix='stage_sound.design',layers=notes,sha256=hashlib.sha256(path(k).read_bytes()).hexdigest(),
                 onsetMs=float(1000.*np.argmax(abs(x)>.12*max(abs(x)))/FS))
        assert r['onsetMs']<19,k
    # Asymmetric membrane modes and a much faster stick transient. The
    # first and fourth are low accents and the third is a lighter rim stroke.
    for i,(hz,d,stick) in enumerate([(94.7,.297,.337),(103.,.242,.47),(131.2,.133,.841),(88.1,.237,.524)]):
        name=names[i]
        t=np.arange(round(FS*(.457+3.17*d)))/FS
        x=modes(t,hz,[(1,.97,d),(1.557,.692,d*.64),(2.124,.323,d*.716),(2.309,.418,d*.399),
                      (2.935,.217,d*.366),(3.514,.241,d*.26),(4.301,.166,d*.181),(5.491,.137,d*.194),
                      (7.467,.13,d*.188),(10.552,.177,d*.081)],.29,.016,.75)
        x+=.43*hit(name,43,796,t,.036)
        x+=stick*noise(t,146,2938,.013)
        x+=.271*noise(t,68,391,.051)
        x+=stick*.275*noise(t,1280,7820,.0087)
        save(name,x,.131,1.31,'short source attack, membrane modes, wooden mallet and gallery')
    t=np.arange(round(FS*.56))/FS
    x=hit('WoodClap',420,5270,t,.006)*.332
    x+=modes(t,796.,[(1,.671,.016),(1.705,.42,.018),(1.287,.581,.021),(3.108,.276,.011),
                      (5.32,.118,.0087),(6.931,.177,.014)],.12,.004,.13)
    x+=noise(t,370,6514,.006)*.63+noise(t,230,2181,.014)*.248
    save('WoodClap',x,.117,1.38,'short attack and resonant wood')
    t=np.arange(round(FS*2.94))/FS
    x=.18*hit('RainBell',841,4690,t,.011,.61)
    for f,start,g in [(1186,0,1.),(1178,.354,.38),(1342,1.097,.481)]:
        part=modes(t,f,[(1,.613,.432),(1.004,.423,.316),(2.19,.192,.291),(2.61,.173,.171),
                       (3.496,.11,.13),(4.67,.068,.057)],offset=.16)
        part+=noise(t,773,4711,.009)*.177
        n=round(FS*start)
        x[n:]+=part[:len(t)-n]*g
    save('RainBell',x,.082,.943,'small bronze bell, three strikes and short field transient')
    for i in range(4):
        name='Volley'+str(i+1)
        t=np.arange(round(FS*.387))/FS
        x=hit(name,74,4300,t,.049)*.937  # no second strike at 162 ms
        if i==0:x[t>.098]=0.
        x+=modes(t,[173.,184.,163.,171.][i],[(1,.471,.026),(1.441,.617,.021),(2.54,.29,.015)],.298,.007)
        x+=noise(t,183,2281,.017)*.214+noise(t,1110,6967,.036)*.035
        save(name,x,.129,.725,'single cut, hide ring and cloth foot')
    t=np.arange(round(FS*.568))/FS
    x=hit('DustKick',72,1524,t,.032)*.592+noise(t,137,942,.065)*.297+noise(t,1170,6843,.067)*.067
    save('DustKick',x,.102,.538,'first bounce and clay scuff')
    t=np.arange(round(FS*.748))/FS
    x=hit('VolleyNet',163,5217,t,.082,.582)*.706+noise(t,633,6310,.08)*.128
    x+=modes(t,251.,[(1,.31,.058),(1.067,.163,.047),(2.441,.168,.076),(3.379,.161,.043)],-.27,.028)
    save('VolleyNet',x,.084,.652,'short rush and taut cords')
