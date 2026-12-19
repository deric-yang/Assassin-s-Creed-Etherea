"""Locate the uninterrupted performance in the Unreal camera ledger.
Validate the edit against moving lenses and the in-game mix against its sources.
Run after record_take.ps1, then use --cut to transcode the same frames.
"""
from pathlib import Path
import argparse,csv,json,re
import numpy as np
from scipy import signal
import soundfile as sf
from halcyon_keys import ROOT,PLATES,evaluate,SPAN
from halcyon_score import VOICE
STEMS=['KingfisherReed','KingfisherDrum','AmberCascade','AzureCascade']

def room(folder):
    r=json.loads((folder/'Take.json').read_text())
    fps=int(r['fps'])
    with (folder/'Picture.csv').open(encoding='utf-8-sig') as f:
        rows=list(csv.DictReader(f))
    assert len(rows)==r['frames']
    eyes=np.array([[float(row[k]) for k in ('x','y','z','fov')] for row in rows])
    edits=np.flatnonzero(np.linalg.norm(np.diff(eyes[:,:3],axis=0),axis=1)>1.4)+1
    entry=np.argmin(np.linalg.norm(eyes[edits,:3]-evaluate(0,0)[0],axis=1))
    cuts=edits[entry:entry+len(PLATES)+1]
    assert len(cuts)==len(PLATES)+1,cuts
    first=int(cuts[0])
    assert abs(cuts[-1]-first-fps*SPAN)<=1,cuts
    def fit(origin):
        gap=[]
        for j,(a,b) in enumerate(zip(cuts,cuts[1:])):
            for frame in range(a,b):
                t=(frame-first+origin)/fps
                eye,_,f=evaluate(j,t)
                gap.append([np.linalg.norm(eyes[frame,:3]-eye),abs(eyes[frame,3]-f)])
        return np.array(gap)
    candidates=[(fit(k),k) for k in [-1,0,1]]
    errors,k=min(candidates,key=lambda x:np.mean(x[0]))
    timing=(cuts-first+k)/fps-np.array([p[0] for p in PLATES]+[SPAN])
    print('Boundaries',cuts.tolist(),'phase',k,'worst eye (m), lens (deg), cut (s)',
          *errors.max(axis=0),np.max(abs(timing)),flush=True)
    assert errors[:,0].max()<.011 and errors[:,1].max()<.01
    assert abs(timing).max()<=1.1/fps
    when=float(rows[first]['clock'])-k/fps
    return dict(offset=when,first=first,end=int(cuts[-1]),phase=k,cuts=cuts.tolist(),
        eyeError_cm=float(errors[:,0].max()*100),lensError_deg=float(errors[:,1].max()),
        editError_ms=float(abs(timing).max()*1000))

def hear(folder,when):
    sr=48000
    Y,hz=sf.read(folder/'Output.wav')
    assert hz==sr and Y.shape[1]==2
    y=Y.mean(axis=1)
    matches={}
    for cue,name in [(t,'VO_B%d'%b) for t,b in VOICE]+[(0.,'S_'+k) for k in STEMS]:
        x,h=sf.read(ROOT/'SourceAssets/Audio/Prepared'/(name+'.wav'))
        if x.ndim==2:x=x.mean(axis=1)
        if h!=sr:x=signal.resample_poly(x,sr,h)
        margin=sr//3
        expected=round((when+cue)*sr)
        search=y[expected-margin:expected+margin+len(x)]
        xy=signal.correlate(search,x,'valid',method='fft')
        peak=int(np.argmax(xy))
        power=np.linalg.norm(x)**2
        score=xy[peak]/np.sqrt(power)/np.linalg.norm(search[peak:peak+len(x)])
        ms=(peak-margin)*1000/sr
        weights=xy[peak]/power
        print(name,'correlation %.4f, delay %+.2f ms, gain %.3f'%(score,ms,weights),flush=True)
        q=matches[name]={'fit':round(float(score),5),'delay_ms':round(ms,2),'gain':round(float(weights),5)}
        if name.startswith('VO'):
            # A camera jump must not silence the last syllables. A single
            # match for the entire line can hide a drop in its second half.
            wet=search[peak:peak+len(x)]
            frame=sr//5
            block=np.arange(0,len(x)-frame+1,frame//2)
            rms=np.array([np.linalg.norm(x[j:j+frame]) for j in block])
            voiced=block[rms>=.154*rms.max()]
            parts=[]
            for j in voiced:
                v=x[j:j+frame]
                s=wet[j:j+frame]
                parts.append([round(float(j)/sr,3),round(float(s@v/(v@v)),4)])
            q['syllables']=parts
            q['weak']=[t for t,g in parts if g<.087]
            print('  lowest voice gain',min(g for _,g in parts),'weak',q['weak'],flush=True)
    return matches

def analyse(name,cut=False):
    assert re.fullmatch(r'halcyon\w+',name)
    folder=ROOT/'Saved/Checks'/name
    r=json.loads((folder/'report.json').read_text(encoding='utf-8-sig'))
    assert r['pass'] and r['swing_voices']==6 and r['swing_score']==4
    edit=room(folder)
    cues=hear(folder,edit['offset'])
    edit['sounds']=cues
    (ROOT/'QA'/(name+'_match.json')).write_text(json.dumps(edit,indent=2))
    for key,q in cues.items():
        assert not q.get('weak') and abs(q['delay_ms'])<112. and q['fit']>(.29 if key.startswith('VO') else .052),key
    if cut:
        from encode_take import transcode
        transcode(name,12,(edit['first'],edit['end']))
        from screening import inspect
        inspect(name,'Cut')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('name')
    p.add_argument('--cut',action='store_true')
    a=p.parse_args()
    analyse(a.name,a.cut)
