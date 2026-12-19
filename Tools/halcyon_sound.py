"""Two Kingfishers. Score and water design from noise, air columns, modal
resonances and a pinch of the project's own applause. No external samples."""
from watch_sound import *
from crane_score import freq
from halcyon_score import ACCENT,TUNE,VOICE
from halcyon import CAST,SPAN,angle,entry
from scipy.ndimage import gaussian_filter1d
from pathlib import Path
FOLDER=ROOT/'SourceAssets/Audio/Prepared'
DIVE=(16.149,22.756)
def reed(r,d,L,bend,k):
    t=grid(L+.027)
    base=freq(d)*.93333333
    # Embouchure, pressure movement, scoops, membrane, opening and closing
    # transients. Vary air velocity for the very short onsets.
    drift=gaussian_filter1d(r.normal(size=len(t)),113)
    f=base*(1.+.031*drift-.035*np.exp(-t/.018))
    f*=np.exp2(ramp(t,L*.51,L*.89)*bend/12.)
    ripples=(5.716+r.uniform(-.35,.35))*t+r.random()
    f*=1.+.0054*ramp(t,.083,.198)*np.sin(TAU*ripples)
    amp=ramp(t,0,.021)*ramp(t,L+.021,L-min(.1,L*.23))
    phase=TAU*np.cumsum(f)/SR
    p=k*(1.+.011*norm(drift)+.041*ramp(t,.081,.25)*np.sin(ripples*TAU-.56))
    a=amp*(1.-.13*ramp(t,.127,.89))*p
    rand=r.random()*1.73
    bore=np.sin(phase)+.219*np.sin(phase*2+1.941+rand)+.169*np.sin(phase*3+.43)
    drive=amp*np.sin(phase+.34)*(.79+.12*p)+.043*air(r,t,212,4341)
    buzz=sg.sosfilt(sg.butter(2,(1984,5652),fs=SR,btype='bandpass',output='sos'),np.tanh(7.*(drive-.562)))
    noise=air(r,t,846,8836)*(.039+.038*np.sin(phase-.35))
    tongue=air(r,t,1936,3926)*np.exp(-t/.035)*ramp(t,0,.006)
    near=(.47*buzz*bore+.45*buzz+.041*np.sin(phase*5.222)*np.exp(-t/.028))
    return (bore+.376*near+noise)*a+.084*tongue

def flute(r):
    y=np.zeros(round(SPAN*SR))
    for q,(at,key,d,bend,k) in enumerate(TUNE):
        placed(y,reed(r,key,d,bend,k),at)
        if q and at-TUNE[q-1][0]-TUNE[q-1][2]>.435:
            t=grid(.225)
            placed(y,air(r,t,659,5217)*.043*np.sin(np.pi*t/.225)**1.64,at-.267)
    return space(y,r,.81)

def strike(r,k,hand):
    t=grid(1.645)
    x=np.zeros_like(t)
    two=(hand=='l')
    base=(92.3+2.87*two)*r.uniform(.987,1.013)
    # Two pitched modes, then the shell, upper hide and beater tick.
    for q,amp,T in [(1.,1.,.355),(1.551,.508,.248),(2.145,.336,.151),(2.314,.192,.136),(3.638,.21,.091),
                    (4.196,.202,.088),(5.843,.119,.062),(8.112,.098,.034),(13.118,.138,.032),(24.721,.088,.031)]:
        sfreq=base*q
        glide=t+.187*k*.062*(1.-np.exp(-t/.062))
        x+=amp*np.sin(TAU*sfreq*glide+r.uniform(-1.,1.))*np.exp(-t/T)
    x+=.53*air(r,t,213,936)*np.exp(-t/.062)
    x+=.311*air(r,t,1068,4019)*np.exp(-t/.019)
    x+=.155*air(r,t,3198,8457)*np.exp(-t/.012)
    return x*ramp(t,0.,.00178)*ramp(t,1.642,1.23)*(.208+.792*k)
def skins(r):
    y=np.zeros(round(SPAN*SR))
    for at,side,k in ACCENT:placed(y,strike(r,k,side),at)
    return space(y,r,.715)

def dive(r,i):
    t=grid(3.468)
    # A pocket of air gives the entry its short fundamental, then a cavity
    # collapses and the falling crown throws a cascade of fine droplets.
    u=1.-.406*i
    x=air(r,t,189,2102)*.88*np.exp(-t/.133)*ramp(t,0,.0039)
    x+=air(r,t,936,9251)*.37*np.exp(-t/.385)*ramp(t,0,.014)
    x+=air(r,t,71,384)*1.354*np.exp(-t/.258)*ramp(t,.019,.093)
    x+=air(r,t,126,2186)*.39*np.exp(-t/.965)*ramp(t,.087,.39)
    x+=np.sin(TAU*(t*91.+16.*t*t-.65*np.exp(-t/.011)))*.59*ramp(t,.013,.055)*np.exp(-t/.163)
    # Dispersion and return. Spread the trailing spray downriver.
    for q in range(393):
        age=.041+2.686*r.beta(.9,2.61)
        size=r.uniform(.268,.993)
        f0=(872.-633.*size)*(1.+1.281*age)
        a=grid(.051+.083*size)
        bubble=np.sin(TAU*f0*a*(1.+a*1.026))*np.exp(-a/(.008+.027*size))*ramp(a,.0,.001)
        fizz=air(r,a,f0*.74,f0*2.35)*np.exp(-a/.024)*.527
        placed(x,bubble+fizz,age,(.12+.237*size)*np.exp(-age/1.35))
    for at,T in [(.244,.11),(.49,.187),(.663,.143),(.92,.24),(1.26,.356)]:
        a=grid(.64)
        placed(x,air(r,a,458,6237)*ramp(a,.0,.023)*np.exp(-a/T),at,.186*u)
    return x*ramp(t,3.426,2.358)*u

def spray(r,i):
    t=grid(SPAN)
    y=np.zeros_like(t)
    leaving=CAST[i]
    when=DIVE[i]
    # A short whistle when loaded, a hinge that oscillates on empty return.
    swing=np.array([angle(i,q-leaving) for q in np.arange(0.,SPAN+.001,.01)])
    turns=np.nonzero(np.diff(np.sign(np.diff(swing))))[0]+1
    for j in turns:
        if abs(swing[j])<.18:continue
        q=j*.01
        length=.332+r.uniform(0.,.145)
        a=grid(length)
        body=np.sin(np.pi*a/length)**1.128
        phase=TAU*(a*173.+a**2*52.+.045*np.sin(TAU*a*13.797))
        pull=air(r,a,322.,1937.)*.258+np.sin(phase)*.912+np.sin(phase*2.94)*.221
        placed(y,body*pull,max(0.,q-.184),.12*abs(swing[j]))
    speed=abs(np.gradient(swing,.01))
    y+=air(r,t,157,1376)*np.interp(t,np.arange(len(speed))*.01,speed)**2*.037
    a=grid(1.249)
    placed(y,air(r,a,641,2464)*np.exp(-a/.173)*ramp(a,0,.041),leaving-.073,.169)
    placed(y,air(r,a,176,1361)*np.exp(-a/.656)*ramp(a,0,.164),leaving-.044,.187)
    splash=dive(r,i)
    if i:
        q=grid(len(splash)/SR)
        splash*=.26+.74*ramp(q,.495,.129)
        splash+=air(r,q,2841,7123)*ramp(q,0,.022)*np.exp(-q/.116)*.245
    else:
        q=grid(.725)
        for d,g in [(.348,.097),(.421,.142),(.478,.171),(.549,.092),(.59,.109)]:
            placed(y,air(r,q,2696,7962)*ramp(q,0.,.004)*np.exp(-q/.03),when+d,g)
    placed(y,splash,when)
    for n in range(5):
        a=grid(.914)
        x=(air(r,a,317,1789)+.36*air(r,a,1963,4777))*ramp(a,0,.133)*ramp(a,.813,.451)
        placed(y,x,when+.971+n*.971,.111-.010*n)
    for q in [7.52,7.907,8.144,8.471,8.82,9.179,9.898,10.354,10.923,11.308,11.691,12.045,12.376,13.454]:
        a=grid(.249)
        stick=air(r,a,301,1136)*np.exp(-a/.043)
        knock=np.cos(TAU*a*r.uniform(164.,196.))*np.exp(-a/.065)
        placed(y,(.71*stick+knock)*ramp(a,0,.004),leaving+q,.128 if q<10. else .187)
    a=grid(1.24)
    placed(y,air(r,a,276,2178)*ramp(a,.0,.058)*np.exp(-a/.26),leaving+12.816,.061)
    clap,rate=sf.read(FOLDER/('S_Applause'+str(i+1)+'.wav'))
    applause=sg.resample_poly(clap,SR,rate)
    placed(y,norm(applause),when+.437,.048+.036*i)
    return space(y,r,.641)

CUE=[('KingfisherReed',flute,.112,.478),('KingfisherDrum',skins,.134,.514),
     ('AmberCascade',lambda r:spray(r,0),.065,.498),('AzureCascade',lambda r:spray(r,1),.045,.364)]
def score():
    meta=FOLDER.parent/'field_manifest.json'
    table=json.loads(meta.read_text())
    t=grid(SPAN)
    duck=np.ones_like(t)
    y=np.zeros_like(t)
    for when,num in VOICE:
        x,sr=sf.read(FOLDER/('VO_B%d.wav'%num))
        duck*=1.-.479*ramp(t,when-.235,when+.027)*ramp(t,when+len(x)/sr+.367,when+len(x)/sr-.08)
        placed(y,sg.resample_poly(x,SR,sr),when,.975)
    for j,(name,fn,level,weight) in enumerate(CUE):
        z=fn(np.random.default_rng(120617+j*31))
        z=.927*np.tanh(z*level/rms(z))*ramp(t,0.,.015)*ramp(t,SPAN-.01,SPAN-.252)*duck
        assert len(z)==round(SPAN*SR) and np.isfinite(z).all()
        f=FOLDER/('S_'+name+'.wav')
        sf.write(f,z,SR,subtype='PCM_16')
        table[:]=[q for q in table if q['name']!=name]
        table.append(dict(name=name,source='Tools/halcyon_sound.py',loop=False,length=SPAN,
                         channels=1,frequency=SR,sha256=hashlib.sha256(f.read_bytes()).hexdigest()))
        print(name,db(z),round(float(np.max(abs(z))),4),flush=True)
        y+=z*weight
    meta.write_text(json.dumps(table,indent=2))
    print('cast and score',db(y),'peak',abs(y).max())
    sf.write(ROOT/'QA/Halcyon/Dress.wav',np.tanh(y),SR,subtype='PCM_16')
    rows=['// Generated by Tools/halcyon_sound.py','#pragma once','namespace KingfisherCalls','{']
    rows.append('    constexpr double When[]={'+','.join(str(s) for s,_ in VOICE)+'};')
    rows.append('    constexpr int32 Who[]={'+','.join(str(z) for _,z in VOICE)+'};')
    rows.append('    constexpr float Gain[]={'+','.join(str(q[-1])+'f' for q in CUE)+'};')
    rows.append('    constexpr const TCHAR* Music[]={'+','.join('TEXT("'+q[0]+'")' for q in CUE)+'};')
    rows.append('    constexpr double Water[]={'+','.join(str(d) for d in DIVE)+'};')
    rows.append('}')
    (ROOT/'Source/Bianjing/KingfisherCalls.inl').write_text('\n'.join(rows)+'\n')
if __name__=='__main__':score()
