"""Bake offline visemes aligned to each final Mandarin WAV. No model at runtime."""
from pathlib import Path
import argparse
import hashlib
import json
import re
import sys
import struct
import numpy as np
from visitor_index import ROOT,recordings
from mien_voice import cues,encode,FPS

WAV=ROOT/'SourceAssets/Audio/Visitors'
RAW=ROOT/'SourceAssets/Audio/Conclave'
BANK=ROOT/'Content/River/Data/Veranda.bin'
REPORT=ROOT/'QA/Listening/Veranda.json'
LEDGER=ROOT/'Design/Voices/Veranda.json'
try:
    from pypinyin import lazy_pinyin
except ImportError:
    sys.path.append(str(ROOT/'QA/Listening/venv/Lib/site-packages'))
    from pypinyin import lazy_pinyin


def spoken(row):
    """Get anchors from the selected take before shortening its room tone."""
    label=row['key']
    f=RAW/(row['take']+'.mp3.alignment.json')
    line=lambda s:re.sub(r'[^一-鿿]','',s)
    actual=line(row['text'])
    letters=lazy_pinyin(actual,errors='ignore',strict=False)
    if not f.exists():
        assert not row['fromAlignment'],label
        # The provider returned one take without letter timestamps. Use
        # uniform anchors before the joint acoustic peak search on that one.
        centres=np.linspace(0.,row['spokenEnd']-row['start'],len(letters),endpoint=False)
        return letters,centres,'acoustic'
    T=json.loads(f.read_text(encoding='utf8'))['alignment']
    pairs=[(c,t) for c,t in zip(T['characters'],T['character_start_times_seconds']) if line(c)]
    # Diction retakes use a few phonetic substitutions. The recorded
    # characters, not the printed variants, drive the matching viseme.
    if 'letterFirst' in row:
        pairs=pairs[row['letterFirst']:row['letterEnd']]
    pairs=[p for p in pairs if p[1]<row['end']-.009]
    if len(pairs)>len(letters) and pairs[-1][0]=='嗯':
        pairs=pairs[:-1]
    assert pairs and abs(len(pairs)-len(letters))<=3,(label,pairs,actual)
    script=''.join(p[0] for p in pairs)
    letters=lazy_pinyin(script,errors='ignore',strict=False)
    at=np.array([p[1] for p in pairs])-row['start']
    assert len(letters)==len(at),(script,letters,at)
    return letters,np.maximum(at,0.)/row.get('rate',1.),'clock'


def prepare(verify):
    rows=list(recordings())
    from visitor_index import LINES
    assert len(rows)==LINES
    bank=bytearray(b'VER1'+struct.pack('<HH',FPS,len(rows)))
    detail={}
    for row in rows:
        label=row['key']
        note=spoken(row)
        meta=dict(row,seconds=row['duration'],words=note[0]+[''],script=row['text'])
        frames,audit=cues(label,meta,0.,source=WAV,pronunciation=note)
        assert 0<len(frames)<65535 and not frames[-1].any(),label
        bank+=encode(label)+struct.pack('<H',len(frames))+frames.tobytes()
        detail[label]=audit
    ledger=dict(count=len(detail),frequency=FPS,channels=['Part','Round','Spread','Lift'],
                file=BANK.name,sha256=hashlib.sha256(bank).hexdigest(),bytes=len(bank),
                acoustic_only=[k for k,v in detail.items() if v['joined']=='acoustic'],
                silent_windows_over_threshold=[k for k,v in detail.items() if v['pause_max']>.08])
    text=(json.dumps(ledger,indent=1)+'\n').encode('utf8')
    if verify:
        assert BANK.read_bytes()==bank and LEDGER.read_bytes()==text
    else:
        BANK.write_bytes(bank)
        LEDGER.write_bytes(text)
    REPORT.parent.mkdir(parents=True,exist_ok=True)
    REPORT.write_text(json.dumps(detail,ensure_ascii=False,indent=1),encoding='utf8')
    print('baked',len(detail),'lines',len(bank),'bytes')
    print('quiet motion',len(ledger['silent_windows_over_threshold']),
          'weak',sum(v['max'][0]<.25 for v in detail.values()),
          'peak',max(v['pause_max'] for v in detail.values()))

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--verify',action='store_true')
    prepare(parser.parse_args().verify)
