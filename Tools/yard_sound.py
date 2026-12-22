"""Village activities. Original PCM foley, four takes per gesture.
The three avian signatures are games of imitation, not species recordings.
"""
from sow_sound import ROOT,OUT,HZ,np,signal,sf,json,hashlib


def sound(name,take):
    n=('Dove','Finch','Skylark','Reeler','BatWind','PotRim','EarthTap','SparrowWing').index(name)
    rnd=np.random.default_rng(326715+n*157+take*31)
    def vary(a=1.,s=.076):return a*rnd.uniform(1.-s,1.+s)
    span=(1.54,1.435,1.58,1.09,1.12,1.17,.636,.846)[n]
    t=np.arange(round(HZ*span))/HZ
    wave=np.zeros_like(t)
    tau=np.pi*2.
    def breath(f1,f2):
        return signal.sosfilt(signal.butter(2,[f1,f2],fs=HZ,btype='bandpass',output='sos'),rnd.standard_normal(t.shape))
    air=breath(771.,4871.)
    low=breath(146.,1273.)
    def gate(z,length,low=.014,high=.042):
        return np.clip(z/low,0.,1.)**1.15*np.clip((length-z)/high,0.,1.)**1.5
    def pipe(st,dur,f0,curve,warp,volume):
        v=t-st
        u=np.maximum(0.,v)
        q=np.clip(v/dur,0.,1.)
        glide=f0+curve*(3.-2.*q)*q*q+warp*np.sin(q*np.pi)
        freq=glide*(1.-.06*np.exp(-64.*u)+.009*np.sin(tau*7.*u)+breath(3.,33.)*.189)
        phase=tau*np.cumsum(freq)/HZ
        core=np.sin(phase)+.098*np.sin(phase*2.+.651)+.031*np.sin(phase*3.+.49)
        wave[:]+=volume*gate(v,dur,.021,.06)*(core*(.971+.029*np.sin(tau*15.*v))+.18*air+.056*low)
    def knock(at,f0,amp,grow,bright=1.):
        v=t-at
        w=np.maximum(v,0.)
        up=np.minimum(w/.0024,1.)
        for rate,v0,drain in [(1.,.91,1.),(1.734,.37,1.56),(2.817,.61,1.91),(4.76,.24,2.84),(6.11,.109,2.1)]:
            wave[:]+=up*np.sin(tau*v*vary(f0*rate,.013))*amp*v0*np.exp(-w*drain*grow)
        wave[:]+=up*np.exp(-w*91.)*amp*bright*(air*1.91+low*1.269)
    if n==0:
        pipe(.011,vary(.281),vary(526.,.017),-29.,39.,.66)
        pipe(.433,vary(.59),vary(431.,.015),-28.,21.,.98)
    elif n==1:
        for i,p in enumerate([1397.,1541.,1462.]):
            pipe(.023+.247*i,vary(.175),vary(p,.011),-213.,277.,vary(.816))
    elif n==2:
        for i,p in enumerate([837.,1096.,1431.,1205.,1364.,1698.]):
            pipe(.019+.137*i,vary(.167),vary(p,.012),84.-i*21.,201.,.812)
        pipe(.913,.226,1773.,-497.,161.,.74)
    elif n==3:
        for i,at in enumerate([.022,.159,.261,.446,.663,.838]):
            knock(at+vary(.007,.417),vary(413.-i*12.,.111),vary(.163,.485),71.,.081)
        drag=(.72+.168*np.sin(tau*13.423*t+take))*(.836+.11*np.cos(tau*41.*t-take))
        wind=breath(131.,672.)
        f=(187.+19.*take)*(1.+.23*t+.09*np.sin(11.64*t)+.07*np.sin(59.21*t))*drag**.114
        phase=tau*np.cumsum(f)/HZ
        wood=.204*np.sin(phase)+.151*np.sin(2.01*phase)+.067*np.sin(3.864*phase)
        wave[:]+=gate(t,.962,.122,.365)*drag**1.398*(wind*.649+air*.041+wood)
        wave[:]+=gate(t-.411,.342,.21,.163)*np.sin(tau*np.cumsum(561.+np.sin(t*21.)*51.)/HZ)*.039
    elif n==4:
        soft=breath(116.,649.)
        wave[:]+=soft*gate(t,1.047,.318,.611)
        for i in range(7):
            at=.011+i*.094+rnd.random()*.117
            wave[:]+=gate(t-at,vary(.178),.051,.12)*(air*.177+low*.769)*vary(.517,.457)
        knock(.041,vary(374.),.086,31.,.236)
    elif n==5:
        knock(.001,vary(791.,.011),.712,7.5,.715)
        knock(.057,vary(429.,.036),.501,16.,1.13)
        knock(.146,vary(311.),.348,38.,.92)
        knock(.278,vary(941.,.029),.19,10.,.47)
    elif n==6:
        knock(.0,vary(149.),1.13,42.,1.03)
        knock(.121,vary(217.),.59,45.,.94)
        wave[:]+=gate(t-.132,.228,.037,.094)*(.432*low+.124*air)
    else:
        for i in range(7):
            start=.009+.092*i+rnd.random()*.019
            wave[:]+=gate(t-start,.131,.038,.079)*(breath(91.,556.)+.111*low+.048*air)*(.87-i*.089)
            knock(start+.018,vary(155.),.117-i*.009,48.,.361)
    tail=np.zeros_like(t)
    for delay in (.044,.081,.161,.239,.311,.471) if n<3 else (.033,.054,.114):
        i=round(HZ*delay)
        tail[i:]+=wave[:-i]*np.exp(-4.81*delay)*(.24 if n<3 else .131)
    wave+=tail
    # Centre DC and remove sub-audible components before normalising peaks.
    wave=signal.sosfilt(signal.butter(2,66.,fs=HZ,btype='highpass',output='sos'),wave)
    wave*=np.clip((span-t)*19.,0.,1.)
    return wave*((.378 if n<3 else .633)/np.max(abs(wave)))


def main():
    source='Tools/yard_sound.py'
    path=OUT.parent/'field_manifest.json'
    rows=[x for x in json.loads(path.read_text(encoding='utf-8')) if x['source']!=source]
    for stem in ('Dove','Finch','Skylark','Reeler','BatWind','PotRim','EarthTap','SparrowWing'):
        for take in range(4):
            audio=sound(stem,take)
            name=stem+str(take+1)
            f=OUT/('S_'+name+'.wav')
            sf.write(f,audio,HZ,subtype='PCM_16')
            rows.append(dict(name=name,channels=1,frequency=HZ,source=source,loop=False,
                             length=len(audio)/HZ,sha256=hashlib.sha256(f.read_bytes()).hexdigest()))
    assert len(rows)==len(set(x['name'] for x in rows))
    path.write_text(json.dumps(rows,indent=1,ensure_ascii=False),encoding='utf-8')


if __name__=='__main__':main()
