"""Measure a UE offline master against its source recordings, without using the microphone."""
from pathlib import Path
import sys,json,csv
import numpy as np
import scipy.signal as sig
import soundfile as sf

ROOT=Path(__file__).resolve().parents[1]
def db(x):
    return round(20*np.log10(max(1e-10,np.std(x))),3)
def check(case,refs):
    path=Path(case)
    if not path.is_dir():path=ROOT/'Saved/Checks'/case
    stem=path.name
    out=ROOT/'QA'/(stem+'_mix.json')
    x,fs=sf.read(path/'Output.wav',always_2d=True)
    count=len(x)
    left,right=x.T
    expected=float(list(csv.DictReader((path/'Mix.csv').open()))[-1]['time'])
    stats=dict(source=str(path.resolve().relative_to(ROOT)),file='Output.wav',frames=count,rate=fs,
               duration=count/fs,planned=expected,peak=float(np.max(abs(x))),
               clipped=int(np.sum(abs(x)>=.999)),db=db(x),separation=db(left-right),clips={})
    print(stem,'peak %.4f, RMS %.2f dBFS, L-R %.2f, drift %.3f s' % (
        stats['peak'],stats['db'],stats['separation'],count/fs-expected))
    wet=sig.resample_poly(x.mean(axis=1),32000,fs)
    for name in refs:
        y,r=sf.read(ROOT/'SourceAssets/Audio/Prepared'/(name+'.wav'))
        y=sig.resample_poly(y if y.ndim==1 else y.mean(axis=1),32000,r)
        y=y[len(y)//5:len(y)*4//5]
        c=sig.correlate(wet,y,method='fft',mode='valid')/np.dot(y,y)
        k=np.argmax(c)
        matches=float(np.corrcoef(wet[k:k+len(y)],y)[0,1])
        stats['clips'][name]=dict(at=k/32000,score=round(matches,4),gain=round(float(c[k]),4))
        print(name,'%.3f %.3f'%(k/32000,matches))
    stats['begin']=[]
    for i in range(15):
        y=x[int(i*.2*fs):int((i+1)*.2*fs)]
        stats['begin'].append(dict(t=round(.2*i,2),db=db(y),high=db(np.diff(y,axis=0))))
    stats['valid']=(stats['peak']>.01 and not stats['clipped'] and abs(count/fs-expected)<.046
                    and all(item['score']>.28 for item in stats['clips'].values()))
    out.write_text(json.dumps(stats,indent=2))
    if not stats['valid']:raise SystemExit(1)
if __name__=='__main__':check(sys.argv[1],sys.argv[2:])
