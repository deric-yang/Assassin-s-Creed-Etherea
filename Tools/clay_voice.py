"""Make sentence-length edits to twelve licensed project performances.

No synthesis or new takes. The old takes and the original edit decision
list stay immutable. An observation on paper is never spoken by a witness.
"""
from pathlib import Path
import argparse
import io
import json
import hashlib
import re
import wave
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
VOICES=ROOT/'Design/Voices'
WAV=ROOT/'SourceAssets/Audio/Visitors'
TIMING=ROOT/'SourceAssets/Audio/Conclave'
RATE=24000

def letters(txt):
    return re.sub('[^一-鿿]','',txt)

def boundary(signal,left,right):
    # Centre 42 ms of near-silence in the intersentence gap. Keep the
    # stressed final syllable and the next inhalation on their own sides.
    assert right-left>.10
    mid=(left+right)/2
    pts=np.arange(round((left+.035)*RATE),round((right-.045)*RATE),24)
    width=round(.021*RATE)
    e=np.r_[0.,np.cumsum(signal.astype(np.float64)**2)]
    rms=np.sqrt((e[pts+width]-e[pts-width])/(width*2))
    score=rms+(np.abs(pts/RATE-mid)/(right-left))*24
    i=np.argmin(score)
    return int(pts[i]),float(rms[i])

def cut(master,who,caption):
    src=(WAV/('VO_'+master['key']+'.wav')).read_bytes()
    assert hashlib.sha256(src).hexdigest()==master['wav']
    assert master['fromAlignment'] and master['start']==0.0 and master.get('rate',1.)==1.
    align=json.loads((TIMING/(master['take']+'.mp3.alignment.json')).read_text(encoding='utf8'))['alignment']
    chars=[(c,t,u) for c,t,u in zip(align['characters'],align['character_start_times_seconds'],
                align['character_end_times_seconds']) if letters(c) and t<master['end']-.009]
    base=''.join(c for c,_,_ in chars)
    full=letters(master['text'])
    assert base==full or base==full+'嗯',(base,full)
    q=letters(caption)
    assert full.count(q)==1 and 2<=len(q)<len(full)
    first=full.index(q)
    last=first+len(q)
    key='Q2'+hashlib.sha256((who+'|'+caption).encode()).hexdigest()[:10]
    with wave.open(io.BytesIO(src),'rb') as w:
        assert (w.getframerate(),w.getnchannels(),w.getsampwidth())==(RATE,1,2)
        sig=np.frombuffer(w.readframes(w.getnframes()),'<i2')
    lo=0
    hi=round(master['end']*RATE)
    edits=[]
    if first:
        lo,quiet=boundary(sig,chars[first-1][2],chars[first][1])
        edits.append(quiet)
    if last<len(full):
        hi,quiet=boundary(sig,chars[last-1][2],chars[last][1])
        edits.append(quiet)
    a=sig[lo:hi].astype(np.float64)
    fade=np.linspace(0,1,round(.009*RATE))
    if first:a[:len(fade)]*=fade
    if last<len(full):a[-len(fade):]*=fade[::-1]
    a=np.pad(np.rint(a).astype('<i2'),(0,round(.16*RATE)))
    f=io.BytesIO()
    with wave.open(f,'wb') as w:
        w.setparams((1,2,RATE,0,'NONE','not compressed'))
        w.writeframes(a.tobytes())
    out=f.getvalue()
    assert hi>lo and len(a)>RATE//2 and max(edits)<350,(key,edits)
    info=dict(master,key=key,text=caption,start=lo/RATE,end=hi/RATE,firstLetter=chars[first][1],
              alignedEnd=chars[last-1][2],spokenEnd=min(hi/RATE,chars[last-1][2]+.02),
              duration=round(len(a)/RATE,6),pause=round(hi/RATE-chars[last-1][2],5),
              peak=round(float(np.max(np.abs(a.astype(float))))/32768.,6),flags=[],
              letterFirst=first,letterEnd=last,editRms=round(max(edits),4),
              original=master['key'],originalWav=master['wav'],wav=hashlib.sha256(out).hexdigest())
    return info,out

def publish(verify):
    masters=[r for r in json.loads((VOICES/'tales.json').read_text(encoding='utf8')) if r['key'].startswith('Q2')]
    source=(ROOT/'Design/Reeds/2_Clay.txt').read_text(encoding='utf8').splitlines()
    quotes=[l.split('|')[0].split(' ',1) for l in source if l.startswith(('Jin ','Zou ','Fa '))]
    assert len(masters)==len(quotes)==36
    actors={r[1:].split('|')[0]:r.split('|')[3] for r in source if r.startswith('@')}
    results={}
    files={}
    for row,(actor,txt) in zip(masters,quotes):
        voice=actors[actor]
        assert voice==row['voice']
        if row['text']==txt:continue
        r,body=cut(row,voice,txt)
        files[WAV/('VO_'+r['key']+'.wav')]=body
        results[row['key']]=r
        print(r['key'],round(r['start'],3),round(r['end'],3),r['editRms'],r['text'])
    assert len(files)==len(results)==12
    files[VOICES/'Clay.json']=(json.dumps(results,ensure_ascii=False,indent=1)+'\n').encode('utf8')
    for path,data in files.items():
        if verify:assert path.read_bytes()==data,path
        else:path.write_bytes(data)

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--verify',action='store_true')
    publish(cli.parse_args().verify)
