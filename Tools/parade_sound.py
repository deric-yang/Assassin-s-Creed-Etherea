"""Skin, barrel and brass. Original modal synthesis for this scene."""
from hawker_sound import ROOT, DEST, HZ, sf, np, signal, json, hashlib
def play(j,kind):
    drum=kind=='Hide'
    t=np.arange(round((1.21 if drum else 1.516)*HZ))/HZ
    r=np.random.default_rng(525+j*119+int(drum))
    def noise(low,high):
        return signal.sosfilt(signal.butter(2,(low,high),fs=HZ,btype='bandpass',output='sos'),r.standard_normal(len(t)))
    def mode(root,dt,pitch=0.,tau=.016,delay=.0):
        v=np.maximum(t-delay,0.)
        return np.sin(2.*np.pi*(root*v+pitch*tau*(1.-np.exp(-v/tau))))*np.exp(-v/dt)
    if drum:
        root=[100.71,102.81,99.47,100.27][j]
        y=(.93*mode(root,.179,33)+.591*mode(root*1.593,.113,31)+.292*mode(root*2.145,.134,19)+
            .241*mode(root*2.296,.087,28)+.16*mode(root*3.14,.062,38)+.164*mode(358,.037,129)+
            .17*mode(181,.12,3.,delay=.003)+.181*mode(355.,.041,-37.,delay=.004))
        y+=noise(812,3656)*.735*np.exp(-92*t)+.56*mode(818,.016,213)
        y+=noise(263,1292)*.68*np.exp(-36*t)+.142*noise(1750,8980)*np.exp(-138*t)
        y=np.tanh(y*.96)
    else:
        y=t*0.
        for a in (449,568,930,1034,1357,1452,2003,2583,3152,3720,4221,5468,6158):
            for i in (-1,0,1):
                k=(.117+.174*r.random())*(1325./a)**.247
                y+=k*mode(a*r.uniform(.996,1.004)+i*7,r.uniform(.11,.298),-36,.019,r.uniform(0.,.009))
        y+=noise(4100,13600)*.426*np.exp(-58*t)
        y=np.tanh(y*.749)
    y*=np.clip(t/.00061,0,1)*np.clip((t[-1]-t)/.036,0,1)
    for f in ((.0421,.18),(.0578,.086),(.161,.046)):
        i=round(HZ*(f[0]+r.uniform(-.004,.004)))
        y[i:]+=f[1]*y[:-i]
    return .829*y/abs(y).max()
def sheet():
    file=DEST.parent/'field_manifest.json'
    source='Tools/parade_sound.py'
    table=[q for q in json.loads(file.read_text()) if q.get('source')!=source]
    reel=np.zeros(HZ*8)
    for kind in ('Hide','Clash'):
        for j in range(4):
            name='Lion'+kind+str(j+1)
            y=play(j,kind)
            path=DEST/('S_'+name+'.wav')
            sf.write(path,y,HZ,subtype='PCM_16')
            digest=hashlib.sha256(path.read_bytes()).hexdigest()
            table.append(dict(name=name,source=source,loop=False,length=round(len(y)/HZ,6),channels=1,frequency=HZ,sha256=digest))
            events=[[.15,3.5],[.967,4.156],[1.781,4.783],[2.33,5.42,6.07]] if kind=='Hide' else [[1.794],[3.518],[5.428],[6.095]]
            for v in events[j]:
                a=int(HZ*v)
                reel[a:a+len(y)]+=y*(.75 if kind=='Hide' else .231)
    file.write_text(json.dumps(table,ensure_ascii=False,indent=1))
    sf.write(ROOT/'QA/Kin/Arouse.wav',reel,HZ)
if __name__=='__main__':sheet()
