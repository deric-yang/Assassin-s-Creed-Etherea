"""Cut the four takes for each dry workroom cue. Never generates audio."""
from pathlib import Path
import hashlib, json
import numpy as np
from scipy import ndimage, signal
import soundfile as sf

ROOT=Path(__file__).resolve().parents[1]
AUDIO=ROOT/'SourceAssets/Audio'
MASTER=AUDIO/'Within/Artisans'
DEST=AUDIO/'Prepared'
RECEIPT=ROOT/'Design/Voices/Artisans.json'
MANIFEST=AUDIO/'field_manifest.json'
RATE=32000
# The second cluster sounds like short paper turns, not like fine pottery.
# Keep the existing PotRim variations at the kiln.
CUTS={
    'DryFringe':[(.301,2.56),(4.009,6.09),(8.447,9.362),(13.02,14.65)],
    'WoodKey':[(16.275,16.847),(16.853,18.23),(19.798,21.116),(21.176,22.341)],
    'ChestLid':[(24.479,25.637),(25.667,26.971),(28.248,29.546),(29.582,30.736)]
}

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def cut(x,r,key,t0,t1):
    # Remove low-level broadband hiss during the pauses. Match active
    # passages rather than silence, with soft saturation for single pops.
    y=x[round(t0*r):round(t1*r)].copy()
    lo={'DryFringe':360,'WoodKey':96,'ChestLid':222}[key]
    hi={'DryFringe':12503,'WoodKey':8614,'ChestLid':7566}[key]
    y=signal.sosfilt(signal.butter(3,[lo,hi],btype='bandpass',fs=r,output='sos'),y)
    rms=ndimage.uniform_filter1d(y*y,size=round(.018*r))
    noise=max(float(np.quantile(rms,.073)),7e-10)
    floor=ndimage.maximum_filter1d(rms,round(.031*r))
    g=np.clip((floor/noise-1.16)/3.1,0.,1.)
    y*=ndimage.uniform_filter1d(g,round(.011*r))*.957+.043
    y=signal.resample_poly(y,2,3)
    n=int(.024*RATE)
    y[:n]*=np.sin(np.linspace(0.,np.pi/2,n))**2
    y[-n:]*=np.cos(np.linspace(0.,np.pi/2,n))**2
    gain=min(.084/(np.sqrt(np.mean(y*y))+1e-11),1.36/max(np.abs(y)))
    return .829*np.tanh(y*gain/.829)

def design(meta,dest):
    tasks=json.loads((ROOT/'Design/Voices/ArtisansRequest.json').read_text(encoding='utf8'))
    p,=MASTER.glob('*.wav')
    assert p.stat().st_size==6144044 and p.with_suffix('.dat').stat().st_size==437238
    assert sha(p)==tasks['wav'] and sha(p.with_suffix('.dat'))==tasks['latents']
    x,r=sf.read(p,always_2d=True)
    assert x.shape==(r*32,2) and r==48000
    rows=[]
    for key,segments in CUTS.items():
        assert len(segments)==4
        for j,(start,end) in enumerate(segments):
            clip=key+str(j+1)
            v=cut(x.mean(axis=1),r,key,start,end)
            q=dest/f'S_{clip}.wav'
            sf.write(q,v,RATE,subtype='PCM_16')
            v,r0=sf.read(q)
            peak=max(abs(v))
            power=float(np.std(v))
            assert r0==RATE and abs(v[0])+abs(v[-1])<.00012 and .017<power<.09 and peak<.84
            rows.append(dict(name=clip,loop=False,source=p.relative_to(ROOT).as_posix(),master=sha(p),
                             start=start,end=end,sha256=sha(q),rate=r0,length=len(v)/r0,
                             peak=round(float(peak),6),rms=round(power,6),mix='ash_foley.cut'))
    assert len(set(q['sha256'] for q in rows))==len(rows)
    RECEIPT.write_bytes((json.dumps(rows,indent=1)+'\n').encode())
    meta.extend(rows)

if __name__=='__main__':
    names={k+str(j+1) for k in CUTS for j in range(4)}
    meta=[x for x in json.loads(MANIFEST.read_text()) if x['name'] not in names]
    design(meta,DEST)
    MANIFEST.write_text(json.dumps(meta,indent=2))
    print('BIAN artisans',len(names),'cuts,',sum((DEST/f'S_{n}.wav').stat().st_size for n in names),'bytes')
