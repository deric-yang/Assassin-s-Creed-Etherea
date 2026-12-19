"""Audition a release only on phrases cut during a sustained final.

No speech synthesis or new words. Keep the time of every original attack,
only extending a confident final periodic vowel by up to 123 ms. Everything
before the overlap is bit-identical to the dry master.
"""
from voice_audit import *
import argparse,shutil

ROOM=ROOT/'QA/Mien/Release'
DRY=ROOT/'SourceAssets/Audio/Cast/Dry'
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def db(x):
    return round(float(10*np.log10(1.e-12+np.mean(x*x))),3)

def finish(raw,sr):
    assert sr==32000
    # Work before the delivery taper rather than estimating pitch on the fade.
    m=lambda ms:int(round(sr*.001*ms))
    cut=len(raw)-m(10)
    n=m(25)
    patch=raw[cut-n:cut]
    level=db(raw[-m(22):-m(8)])
    info=dict(level=level)
    if level < -37.:return raw,info
    lags=np.arange(m(2.7),m(14.7))
    before=np.lib.stride_tricks.sliding_window_view(raw,n)[cut-n-lags]
    num=before@patch*2.
    den=np.dot(patch,patch)+np.sum(before**2,axis=-1)+1.e-10
    scores=num/den
    peaks=signal.find_peaks(scores)[0]
    if not len(peaks):return raw,info
    j=peaks[np.argmax(scores[peaks]-.014*(lags[peaks]/m(10)))]
    p,q=int(lags[j]),float(scores[j])
    info.update(hz=round(sr/p,1),score=round(q,3))
    if q<.67:
        # No established vowel. Soften the final 16 ms of the existing tail.
        y=raw.copy()
        y[-m(16):]*=np.cos(np.linspace(0.,np.pi/2,m(16)))
        info.update(extra=0.,soften=True)
        return y,info
    # Find a multi-cycle patch with both a stable seam and some variation.
    w=min(int(round(p*1.28)),m(11))
    options=np.arange(max(p,m(16)),m(55))
    pairs=np.lib.stride_tricks.sliding_window_view(raw,w)[cut-w-options]
    target=raw[cut-w:cut]
    fit=2.*(pairs@target)/(target@target+np.sum(pairs*pairs,axis=-1)+1.e-10)
    ix=np.argmax(fit)
    span=int(options[ix]) if fit[ix]>.76 else p
    if span<w:w=span
    at=cut-span
    # Correct small gain differences over the overlap in the loop.
    left=raw[at-w:at].copy()
    right=raw[cut-w:cut]
    scale=np.clip(np.linalg.norm(right)/(np.linalg.norm(left)+1e-9),.76,1.16)
    buf=raw[at:cut].copy()
    u=np.linspace(0.,np.pi/2,w)
    buf[-w:]=buf[-w:]*np.cos(u)**2+left*scale*np.sin(u)**2
    # Use a gentle release and relaxation towards the end. No repeated
    # breath or final consonant. Avoid re-attacking a falling syllable.
    n=m(np.interp(level,[-37.,-29.,-22.,-14.],[43.,62.,89.,120.]))
    t=np.arange(n,dtype=float)/n
    s=np.arange(n)*(1.-.032*t-.006*t**2)
    out=np.interp(s,np.arange(span),buf,period=span)*scale
    out*=np.cos(.5*np.pi*t)**2*np.exp(-.94*t)
    ramp=right*np.cos(u)**2+left*scale*np.sin(u)**2
    y=np.r_[raw[:cut-w],ramp,out, np.zeros(m(13))]
    info.update(extra=round((len(y)-len(raw))/sr,5),seam=round(float(fit[ix]),2),span=span)
    return y,info

def test(keys):
    ROOM.mkdir(exist_ok=True,parents=True)
    notes={}
    reel=[]
    for key in keys:
        name='VO_'+key+'.wav'
        source=DRY/name if (DRY/name).is_file() else OUT/name
        x,sr=mono(source)
        y,info=finish(x,sr)
        assert -.969<np.min(y) and np.max(y)<.969
        if info.get('extra') is not None:
            target=ROOM/name
            sf.write(target,y,sr,subtype='PCM_16')
            info.update(after=sha(target))
        info.update(original=sha(source),seconds=round(len(x)/sr,6))
        notes[key]=info
        if len(keys)<=27:
            print(key,info['level'],info.get('score'),info.get('extra'))
            for z in [x,y]:
                reel.extend([z[-int(sr*(1.14+(len(z)-len(x))/sr)):],np.zeros(12000)])
    if reel:sf.write(ROOM/'Listen.wav',np.hstack(reel),sr)
    (ROOM/'Notes.json').write_text(json.dumps(notes,indent=2))
    return notes

def candidates():
    lines=json.loads((ROOM/'Notes.json').read_text())
    return {k:v for k,v in lines.items() if v['level']>-25.5 and v.get('score',0.)>.765 and v.get('extra',0.)>0.}

def auditions():
    lines=candidates()
    keys=list(lines)
    for i in range(0,len(keys),9):
        clips=[]
        for k in keys[i:i+9]:
            y,sr=mono(ROOM/('VO_'+k+'.wav'))
            clips.extend([y[-round(sr*1.26):],np.zeros(round(sr*.264))])
        sf.write(ROOM/f'Tail{i//9}.wav',np.hstack(clips),sr)
        print(i//9,keys[i:i+9])

def apply(keys):
    assert keys and len(keys)==len(set(keys))
    DRY.mkdir(exist_ok=True,parents=True)
    manifest=DRY.parent/'Release.json'
    rows=json.loads(manifest.read_text())['releases'] if manifest.exists() else {}
    staged=candidates()
    for key in keys:
        note=staged[key]
        name='VO_'+key+'.wav'
        source=DRY/name
        if not source.exists():
            assert sha(OUT/name)==note['original']
            shutil.copyfile(OUT/name,source)
        assert sha(source)==note['original'] and sha(ROOM/name)==note['after']
        x,sr=mono(source)
        y,s=mono(ROOM/name)
        assert s==sr and len(x)<len(y)<=len(x)+.125*sr
        assert np.array_equal(x[:-int(.023*sr)],y[:len(x)-int(.023*sr)])
        assert np.max(abs(y[-320:]))==0.
        assert sha(OUT/name) in (note['original'],note['after']) or sha(OUT/name)==rows.get(key,{}).get('after')
        rows[key]=note
    for key in keys:
        name='VO_'+key+'.wav'
        shutil.copyfile(ROOM/name,OUT/name)
    manifest.write_text(json.dumps(dict(method='Tools/voice_release.py',releases=rows),indent=2))
    print(len(keys),'selected',round(sum(rows[k]['extra'] for k in keys),3),'extra seconds')
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--apply',action='store_true')
    parser.add_argument('keys',nargs='*')
    opts=parser.parse_args()
    if opts.apply:apply(opts.keys)
    elif opts.keys:test(opts.keys)
    else:
        test([p.stem[3:] for p in sorted(OUT.glob('VO_*.wav'))])
        auditions()
