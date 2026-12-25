"""Shopkeepers opposite the college. Keep the earlier face/livery bookings.

The four scripts, generated performances, alignments and the mouth samples
have the same key. Raw takes and service records stay on the recording host.
"""
from pathlib import Path
import argparse
import csv
import hashlib
import json
import re
import struct

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'Content/River/Data'
DESIGN=ROOT/'Design/TwoBanks'


def parts():
    with (DESIGN/'Kitchens.tsv').open(encoding='utf8') as f:
        rows=list(csv.DictReader(f,delimiter='|'))
    assert [r['Id'] for r in rows]==[f'B{i}' for i in range(269,273)]
    for r in rows:
        assert len(re.sub('[^一-鿿]','',r['Mandarin']))==len(r['Reading'].split()),r['Id']
    return rows


def record(rows):
    from voices import RAW,generate
    for r in rows:
        generate(r)
        assert (RAW/(r['Id']+'.mp3')).is_file(),r['Id']


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def extend(vis,addition):
    # Preserve all prior keys and the exact bytes of every other performance.
    from mien_voice import encode,FPS
    assert vis[:6]==b'VIS1'+struct.pack('<H',FPS)
    def length(at):
        return int.from_bytes(vis[at:at+2],'little')
    n=8
    for _ in range(length(6)):
        n+=1+vis[n]
    n_records=length(n)
    i=n+2
    entries={}
    for _ in range(n_records):
        end=i+1+vis[i]
        key=vis[i+1:end].decode('ascii')
        assert key not in entries
        tail=end+2+length(end)*4
        entries[key]=vis[i:tail]
        i=tail
    assert i==len(vis)
    for key,w in addition.items():
        assert w.shape[1]==4 and len(w)>=2 and w.dtype=='u1'
        entries[key]=encode(key)+struct.pack('<H',len(w))+w.tobytes()
    return vis[:n]+struct.pack('<H',len(entries))+b''.join(entries.values()),len(entries)


def bake(rows):
    import numpy as np
    from scipy import signal
    import soundfile as sf
    from voices import RAW
    from voice_audit import mono,normalize,OUT
    from mien_voice import cues,QA
    stamp=QA/'Cues.json'
    bank=DATA/'Mien.bin'
    vis=bank.read_bytes()
    book=json.loads(stamp.read_bytes())
    assert book['sha256']==digest(vis)
    recs={}
    take={}
    for row in rows:
        k=row['Id']
        raw=RAW/(k+'.mp3')
        request=json.loads(raw.with_suffix('.mp3.request.json').read_bytes())
        voice=json.loads(raw.with_suffix('.mp3.alignment.json').read_bytes())['alignment']
        text=row['Mandarin']
        assert request['request']['text']==text==''.join(voice['characters'])
        a,rate=mono(raw)
        a,_=normalize(a,rate,-17.5)
        f=OUT/('VO_'+k+'.wav')
        b=signal.resample_poly(a,32000,rate)
        sf.write(f,b,32000,subtype='PCM_16')
        times=[(l*.45+h*.55) for c,l,h in zip(voice['characters'],voice['character_start_times_seconds'],
                voice['character_end_times_seconds']) if '一'<=c<='鿿']
        pronounced=row['Reading'].split()
        assert len(times)==len(pronounced) and min(np.diff(times))>.028 and times[-1]<len(b)/32000.
        r=dict(script=text,wav=digest(f.read_bytes()),seconds=len(b)/32000.,words=['']+pronounced)
        wave,info=cues(k,r,0.,pronunciation=(pronounced,np.array(times),[]))
        assert np.max(wave[:,0])>120 and not np.any(wave[-1])
        book['cues'][k]=info
        take[k]=wave
        recs[k]=dict(performer=row['Voice'],service='ElevenLabs eleven_v3',language='zh',
                     duration=round(r['seconds'],5),line=text,master=digest(raw.read_bytes()),wave=r['wav'],
                     samples=len(wave),rate=60,visemes=digest(wave.tobytes()))
        print(k,round(r['seconds'],3),len(wave),info['mean_vocality'])
    result,count=extend(vis,take)
    assert extend(result,take)[0]==result
    book.update(sha256=digest(result),count=count,bytes=len(result))
    stamp.write_text(json.dumps(book,ensure_ascii=False,indent=1),encoding='utf8')
    bank.write_bytes(result)
    (DESIGN/'Voices.json').write_bytes((json.dumps(recs,ensure_ascii=False,indent=2)+'\n').encode('utf8'))


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('job',choices=['record','bake'])
    args=parser.parse_args()
    (record if args.job=='record' else bake)(parts())
