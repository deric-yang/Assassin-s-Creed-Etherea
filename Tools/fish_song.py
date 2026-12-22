"""A bamboo fish calling the boat. Three separate breaths through a chipped
mouthpiece, synthesised from jet noise and a settling pipe resonance."""
from sow_sound import ROOT,OUT,HZ,np,signal,sf,json,hashlib

def flute(take):
    rng=np.random.default_rng(127952+take*41)
    t=np.arange(round(HZ*2.064))/HZ
    wave=np.zeros_like(t)
    for i,(pitch,begin,duration) in enumerate([(783.991,.071,.235),(879.998,.472,.291),(659.255,.989,.617)]):
        u=t-(begin+rng.uniform(-.019,.019))
        gate=np.clip(u/.03,0.,1.)**1.23*np.clip((duration-u)/.049,0.,1.)**.629
        air=rng.standard_normal(t.size)
        grain=signal.sosfilt(signal.butter(3,[851,5952],fs=HZ,btype="bandpass",output="sos"),air)
        rasp=signal.sosfilt(signal.butter(2,[pitch*.962,pitch*1.96],fs=HZ,btype="bandpass",output="sos"),grain)
        weight=np.exp(-np.maximum(u,0.)*43.)
        wobble=signal.sosfilt(signal.butter(2,16.,fs=HZ,output='sos'),air)*.087
        f=pitch*(1.-.064*weight+.0052*np.sin(32.*u+i)+wobble-.019*(1.-gate))
        phase=2.*np.pi*np.cumsum(f)/HZ
        b=.54*np.sin(phase)+.086*np.sin(2.*phase+.17)+.025*np.sin(phase*3.-.83)
        wave+=gate*(b*(.913+.082*np.sin(28.*u-i))+.31*rasp+.061*grain)*(.963-i*.061)
        wave+=grain*.113*np.exp(-np.abs(u)*29.)
    wet=np.zeros_like(wave)
    for d in (.041,.087,.112,.182,.346):
        k=int(HZ*d)
        wet[k:]+=wave[:-k]*.102*np.exp(-3.541*d)
    y=wave+wet
    y*=np.minimum(1,np.arange(y.size)[::-1]/740.)
    return y*(.418/np.max(abs(y)))

def main():
    source='Tools/fish_song.py'
    manifest=OUT.parent/'field_manifest.json'
    rows=[r for r in json.loads(manifest.read_text(encoding='utf8')) if r['source']!=source]
    for i in range(4):
        path=OUT/f'S_Minnow{i+1}.wav'
        y=flute(i)
        sf.write(path,y,HZ,subtype='PCM_16')
        rows.append(dict(name=path.stem[2:],channels=1,frequency=HZ,source=source,loop=False,
                         length=len(y)/HZ,sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
    assert len(rows)==len({q['name'] for q in rows})
    manifest.write_text(json.dumps(rows,indent=1,ensure_ascii=False),encoding='utf8')

if __name__=='__main__':main()
