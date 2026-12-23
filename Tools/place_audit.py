"""Compare the saved game mix with the approved dry clips. Requires local source recordings."""
from __future__ import annotations
from pathlib import Path
import argparse
import json
import re
import numpy as np
import soundfile as sf
from scipy import signal

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT/'SourceAssets/Audio/InkField/Edits'
RATE = 12000
BAND = signal.butter(3, [761., 4760.], fs=RATE, btype='bandpass', output='sos')


def select(x):
    return signal.sosfilt(BAND, x, axis=0).astype('f')


def correlate(segment, short, start=0):
    peak = None
    for speaker, long in enumerate(segment.T):
        numerator = signal.correlate(long, short, mode='valid', method='fft')
        energy = np.cumsum(np.r_[0., np.square(long)], dtype=float)
        denominator = np.maximum((energy[len(short):]-energy[:-len(short)])*np.dot(short, short), 1.e-9)**.5
        corr = numerator/denominator
        at = int(np.argmax(corr))
        wave = long[at:at+len(short)]
        rel = float(np.dot(short, wave)/np.dot(short, short))
        now = dict(time=round(start+at/RATE, 4), speaker='LR'[speaker],
                   fit=round(float(corr[at]), 5), gain=round(rel, 4))
        if not peak or now['fit'] > peak['fit']:
            peak = now
    return peak


def reference(key, pitch, begin, length):
    raw, sr = sf.read(SOURCE/('S_'+key+'.wav'), dtype='float32')
    assert sr == 32000
    indices = np.arange(begin*sr, min((begin+length)*sr, len(raw)), sr*pitch/RATE)
    return select(np.interp(indices, np.arange(len(raw)), raw))


def test(folder, log):
    raw, sr = sf.read(folder/'Output.wav', dtype='float32', always_2d=True)
    peak = float(np.max(np.abs(raw)))
    assert sr == 48000 and raw.shape[1] == 2 and peak < .9999
    mix = select(signal.resample_poly(raw, RATE, sr, axis=0))
    timing = np.genfromtxt(folder/'Mix.csv', dtype=None, delimiter=',', names=True, encoding='utf8')
    assert abs(timing['time'][-1]-len(raw)/sr) < .04
    print('stereo', len(raw)/sr, 'peak', round(peak, 5))
    report = dict(peak=peak, duration=len(raw)/sr, points=[], events=[])
    # Both distant cup and near spout enter the attenuation radius at
    # stop 1. The downstream voice becomes distinct at stop 2, where the
    # recording wraps. Fit on each side of that seam. A loud drop may
    # correlate with a bell or a bead elsewhere in the clip, so restrict
    # each search to its physical time of arrival.
    for marker, key, pitch, skip, offset in [(1, 'CupWater', 1.033, .73, 2.1),
                                            (1, 'CupWater', .893, 5.1, 8.37),
                                            (1, 'CupWater', .893, 5.1, 10.61),
                                            (4, 'WhiteSilk', 1., 0., 2.71),
                                            (5, 'RockDrop', .981, 0., 4.3),
                                            (5, 'RockDrop', .981, 0., 8.22)]:
        onset = float(timing['time'][timing['marker']==marker][0])
        start = onset+offset
        clip = mix[int((start-.12)*RATE):int((start+1.51)*RATE)]
        duration = sf.info(SOURCE/('S_'+key+'.wav')).duration
        ref = reference(key, pitch, (skip+pitch*offset)%duration, .88)
        out = correlate(clip, ref, start-.12)
        delta = round(float(out['time'])-start, 5)
        print(key, round(start, 3), delta, out['fit'], out['gain'])
        report['points'].append(dict(name=key, marker=marker, start=start, delta=delta, **out))
    best = {}
    with log.open(encoding='utf-8-sig', errors='replace') as fp:
        for line in fp:
            hit = re.search(r'BIAN foley (Turning|Besom|Sandalwood)([1-4]) (\d+) ([.0-9]+) ([.0-9]+)', line)
            if not hit:
                continue
            family, n, frame, pitch, level = hit.groups()
            key = family+n
            pos = np.argmin(abs(timing['frame'].astype(float)-int(frame)))
            now = timing['time'][pos]
            ref = reference(key, float(pitch), 0., 2.)
            first = max(0, int((now-.175)*RATE))
            clip = mix[first:int((now+.34)*RATE)+len(ref)]
            if len(clip)<len(ref):
                continue
            out = correlate(clip, ref, first/RATE)
            entry = dict(name=key, called=round(float(now), 5), level=float(level), pitch=float(pitch), **out)
            report['events'].append(entry)
            if family not in best or out['fit']>best[family]['fit']:
                best[family] = entry
    for key, row in best.items():
        print(key, row)
    dest = folder/'DryFit.json'
    dest.write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8')
    return report, best


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('name')
    parser.add_argument('--base', type=Path)
    args = parser.parse_args()
    base = args.base or ROOT
    folder = base/'Saved/Checks'/args.name
    src = (base/(args.name+'.log')) if args.base else ROOT/'QA'/('play_'+args.name+'.log')
    report, best = test(folder, src)
    assert set(best) == {'Turning', 'Besom', 'Sandalwood'}
    for name, row in best.items():
        assert row['fit']>.141 and abs(row['time']-row['called'])<.091, row
    for point in report['points']:
        assert point['fit']>.077 and -.02<point['delta']<.31, point
    down = report['points'][1:3]
    assert abs(down[0]['delta']-down[1]['delta'])<.005, down
    print('PASS',len(report['events']),'cues, aligned through the lower basin loop')
