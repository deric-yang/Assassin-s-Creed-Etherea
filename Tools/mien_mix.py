"""Check a Blender mixdown against all of the original staged WAV files."""
import json, numpy as np, soundfile as sf,sys
from pathlib import Path
from scipy import signal
ROOT=Path(__file__).resolve().parents[1]
PLATES=ROOT/'QA/Mien/Plates'
def analyse(edition):
    f=ROOT/'Distribution/Workshop'/(edition+'.json')
    if '--stage' in sys.argv:
        stage=sys.argv[sys.argv.index('--stage')+1]
        assert stage.isalnum()
        f=ROOT/'QA/Mien'/stage/f.name
    elif not f.exists():f=ROOT/'QA/Mien/Stage'/f.name
    reel=json.loads(f.read_text())
    mix,sr=sf.read(PLATES/(edition+'.wav'))
    assert len(mix.shape)==2
    x=mix.mean(axis=1)
    length=round(sr*reel['frames']/60.)
    # Blender completes the final block of 1,024 PCM frames.
    assert 0<=len(x)-length<=1024 and np.abs(x[length:]).max(initial=0.)<.0001
    assert .1<np.abs(x).max()<.998
    results={}
    for cue in reel['cues']:
        source,rate=sf.read(ROOT/'SourceAssets/Audio/Prepared'/(cue['cue']+'.wav'))
        wave=signal.resample_poly(source,sr,rate)
        start=round(sr*(cue['speech']-1)/60.)
        pad=round(sr*.21)
        search=x[start-pad:start+len(wave)+pad]
        response=signal.correlate(search,wave,mode='valid')
        k=int(response.argmax())
        lag=(k-pad)/sr
        rho=np.corrcoef(search[k:k+len(wave)],wave)[0,1]
        print(cue['cue'],round(lag*1e3,3),'ms',round(rho,6))
        results[cue['cue']]=dict(seconds=round(lag,7),correlation=round(float(rho),7))
    (PLATES/(edition+'_audio.json')).write_text(json.dumps(results,indent=2))
    assert all(abs(v['seconds'])<.002 and v['correlation']>.98 for v in results.values())
if __name__=='__main__':analyse(sys.argv[1])
