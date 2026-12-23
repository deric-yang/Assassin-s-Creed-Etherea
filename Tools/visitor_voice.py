"""From original Chinese production takes to individually playable UE voice files.

Source audio, timestamp alignments and immutable receipts stay in the studio.
Write to a separate set so Tools/audio.py's street character census stays exact.
"""
import argparse
import hashlib
import json
import sys
import numpy as np
import soundfile as sf
from scipy import signal
from minglun import ROOT
from conclave import selection, RAW, take
from voice_audit import mono, normalize

OUT = ROOT / 'SourceAssets/Audio/Visitors'
AUDIT = ROOT / 'QA/Listening'
RELEASE = ROOT / 'Design/Voices'
FREQ = 24000


def intervals(mask):
    edges = np.flatnonzero(np.diff(np.r_[False, mask, False].astype(int)))
    return edges.reshape(-1, 2)


def edit(line, mono, hz, data, recorded):
    chars = data.get('characters', [])
    positions = data.get('character_start_times_seconds', [])
    target = recorded.split(' [short pause]')[0]
    guarded = recorded.endswith(' 嗯。')
    samples = round(.01*hz)
    z = mono[:len(mono)//samples*samples].reshape(-1,samples)
    env = np.sqrt(np.mean(z**2, axis=1))
    # Capture quiet voiced remainders, even if the pause carries room tone.
    floor = min(.022, max(.0017, 2.25*np.percentile(env,9), .045*np.percentile(env,92)))
    speech = (env > floor)
    dur = len(mono)/hz
    active = np.flatnonzero(speech)
    assert len(active)>9 and len(env)>32, line
    first = max(0., active[0]/100.-.105)
    actual = min(dur,active[-1]/100.+.01)
    start = float(positions[0]) if positions else first
    tail = (len(target.rstrip('！，。？！、’”」』…？ '))-1)
    aligned = data.get('character_end_times_seconds', [])
    last = float(aligned[min(tail,len(aligned)-1)]) if aligned else actual
    cut = min(dur, actual + .21)
    notes = []
    pause = 0.
    if guarded:
        # Real silence before the recorded guard, NOT blindly the end of
        # the string. V3 can assign part of the guard to punctuation.
        candidates = []
        for a,b in intervals(~speech):
            if b-a < 14 or b >= active[-1] or a < 28:
                continue
            gap = (b-a)/100
            guard = actual - b/100.
            if not .05 < guard < 1.59 or gap < .145:
                continue
            cost = abs(a/100.-last) + .29*abs(guard-.51) - .47*min(gap, .88)
            candidates.append((cost, a/100., gap, guard))
        if candidates:
            score, end, pause, guard = min(candidates)
            cut = end+min(.175, pause*.61)
            if abs(end-last)>.43 or guard>1.2 or pause<.24:
                notes.append('inspect_gap')
            actual = end
        else:
            notes.append('inspect_tail')
    elif dur-actual<.08:
        notes.append('ends_early')
    if abs(actual-last)>.75:
        notes.append('alignment')
    repair = AUDIT/'Cuts.json'
    if not repair.is_file():repair = RELEASE/'Cuts.json'
    if repair.is_file():
        overrides = json.loads(repair.read_text(encoding='utf8'))
        if line in overrides:
            entry = overrides[line]
            cut = float(entry.get('out',cut))
            first = float(entry.get('in',first))
            if not 0 <= first < cut <= dur+.001:
                raise ValueError(line)
            actual = min(cut,entry.get('last',actual))
            notes = ['listened']
    body = mono[round(first*hz):round(cut*hz)]
    assert .44 < cut-first < 32., line
    # 8 ms smoothing on dry edits, 55 ms on room tone. Do not
    # erase the release of an unvoiced consonant.
    wave,gain=normalize(body,hz,-18.5)
    ramp=round(hz*np.clip((cut-actual)*.68,.006,.065))
    wave[-ramp:]*=np.linspace(1.,0.,ramp)
    tail_len=int(hz*.16)
    x = np.pad(wave,(0,tail_len))
    pg = signal.resample_poly(x,FREQ,hz)
    peak = np.max(np.abs(pg))
    if peak>.948:
        pg *= .948/peak
        gain *= .948/peak
    info = dict(duration=round(len(pg)/FREQ,4),start=round(first,4),
        end=round(cut,4),spokenEnd=round(actual-first,4),
        firstLetter=round(max(first,start)-first,4),alignedEnd=round(last-first,4),
        pause=round(pause,4), flags=notes,
        gain=round(float(gain),5),peak=round(float(np.max(np.abs(pg))),5))
    return pg, info


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def make(r):
    key = r['Id']
    src = take(r)
    raw = RAW / (src['Id']+'.mp3')
    if not raw.exists():
        return None
    rec=json.loads(raw.with_suffix('.mp3.request.json').read_text(encoding='utf8'))
    assert src['Mandarin'] == rec['request']['text'],key
    assert rec['bytes'] == raw.stat().st_size
    p = raw.with_suffix('.mp3.alignment.json')
    align = json.loads(p.read_text(encoding='utf8'))['alignment'] if p.is_file() else {}
    wave, hz = mono(raw)
    data,info = edit(key,wave,hz,align,src['Mandarin'])
    # Children's lines are performed by adults. Alter the tempo of the
    # selected take before deriving lips, durations and Unreal sound waves.
    rate = {'D115':114,'D116':114,'D120':114,'P073':116,'P075':112,'P079':114}.get(key)
    if rate:
        data = signal.resample_poly(data,100,rate)
        info.update(duration=round(len(data)/FREQ,4),rate=rate/100,
                    peak=round(float(np.max(np.abs(data))),5))
    wav = OUT / ('VO_'+key+'.wav')
    sf.write(wav,data,FREQ,subtype='PCM_16')
    return dict(key=key,take=src['Id'],voice=r['Voice'],text=r['Mandarin'],
                fromAlignment=bool(align),**info,sha256=digest(raw),wav=digest(wav))


def cut(group, publish=False):
    OUT.mkdir(exist_ok=True,parents=True)
    AUDIT.mkdir(exist_ok=True,parents=True)
    cast=selection(group)
    rows=[r for r in (make(row) for row in cast) if r]
    flags=[r['key'] for r in rows if r['flags'] not in ([],['listened'])]
    print(group,len(rows),'of',len(cast),sum(round(r['duration'],1) for r in rows),'s',len(flags),'flagged',flags[:33])
    if publish:
        assert len(rows)==len(cast) and not flags
        RELEASE.mkdir(exist_ok=True,parents=True)
    out = (RELEASE if publish else AUDIT)/(group+'.json')
    out.write_bytes((json.dumps(rows,indent=1,ensure_ascii=False)+'\n').encode('utf8'))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('groups',nargs='+')
    p.add_argument('--publish',action='store_true')
    options=p.parse_args()
    for group in options.groups:
        cut(group,options.publish)
