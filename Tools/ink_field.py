"""Edit original field sounds for spatial playback. Run from Bianjing.
The signed generation files remain private source records. A clean checkout
can check the packaged sound assets against the inventory with --verify.
"""
from pathlib import Path
import json
import hashlib
import argparse
import math

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT/'SourceAssets'/'Audio'/'InkField'
INDEX = ROOT/'Design'/'Voices'/'InkField.json'
OUTPUT = SRC/'Edits'
DEST = ROOT/'Content'/'River'/'Audio'
# Source, seconds IN/OUT, high-pass (Hz), low-pass (Hz),
# mean level (dBFS), pitch at the editing bench. Accents are deliberately
# in different parts of each cut.
CUTS = {
    'Turning': ('Folio', [(0.353, 1.180), (3.804, 4.773), (6.668, 7.466), (9.701, 10.293)],
                158, 10540, -26., 1.),
    'Besom': ('Sweep', [(1.024, 1.498), (2.012, 2.398), (2.856, 3.284), (4.565, 5.054)],
              190, 7810, -28., .864),
    'Sandalwood': ('Mala', [(.372, 1.16), (3.918, 4.295), (6.885, 7.432), (9.799, 10.441)],
                   309, 6412, -29., .875)
}

RATE = 32000


def digest(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()


def record():
    return json.loads(INDEX.read_bytes())


def edit():
    import numpy as np
    import soundfile as sf
    import scipy.signal as dsp

    rng = np.random.default_rng(153083)
    OUTPUT.mkdir(parents=True, exist_ok=True)
    work = dict(generator='OpenAI Sound', originals={}, edits=[])
    cache = {}

    def field(name):
        if name not in cache:
            obj = json.loads((SRC/(name+'.json')).read_bytes())
            for k, value in obj['output'].items():
                assert digest(SRC/k) == value['sha256']
            work['originals'][name] = obj
            wave, sr = sf.read(SRC/(name+'.wav'), always_2d=True)
            assert sr == 48000 and wave.shape[1] == 2
            cache[name] = wave.mean(axis=1)
        return cache[name]

    def take(key, source, t0, t1, lo, hi, target, shift, fade=0.):
        raw = field(source)[round(t0*48000):round(t1*48000)]
        # De-emphasise footsteps and HVAC-like low ambience. Keep the low
        # masonry resonance of the waterfall but give the book a lighter body.
        freq = dsp.butter(3, [lo, hi], btype='bandpass', fs=48000, output='sos')
        x = dsp.sosfiltfilt(freq, raw)
        n, d = 2000, round(3000*shift)
        g = math.gcd(n, d)
        y = dsp.resample_poly(x, n//g, d//g)
        if source == 'Rill':
            # Replace the hard, almost metallic high accents in this
            # take with the continuous trickle from a little earlier.
            source_time = t0 + np.arange(len(y))*shift/RATE
            clean = np.roll(y, round(1.536*RATE))
            for centre in (3.965, 6.11, 7.729, 11.39, 14.042):
                a = np.clip((.419-np.abs(source_time-centre))/.162, 0., 1.)
                a = (.5-.5*np.cos(a*np.pi))*np.pi*.5
                y = np.cos(a)*y+np.sin(a)*clean
        if source == 'Grotto':
            # A single nearby plop would otherwise bury all the distant
            # droplets and announce every repeat in the passage.
            travel = (t0 + np.arange(len(y))*shift/RATE - 8.887)/.249
            y *= 1.-.725*np.exp(-travel**2)
        if fade:
            # Cross the two ends; avoid isolated clicks. Both sides
            # of the seam itself are from consecutive input samples.
            n = round(fade*RATE)
            phase = np.sin(np.linspace(0., np.pi*.5, n))**2
            y = np.concatenate((y[n:-n], y[-n:]*np.cos(phase*np.pi*.5)+y[:n]*np.sin(phase*np.pi*.5)))
        else:
            w = round(RATE * (.034 if key.startswith('Besom') else .019))
            r = round(RATE * (.054 if key.startswith('Sandalwood') else .082))
            y[:w] *= np.sin(np.linspace(0., np.pi/2., w))**2
            y[-r:] *= np.cos(np.linspace(0., np.pi/2., r))**2
        def level(a):
            return float(10.*np.log10(np.mean(a*a)+1.e-15))
        gain = min(10.**((target-level(y))*.05), .999/max(abs(y)))
        y = 1.02*np.tanh(y*gain*1.16)*.922
        if not fade:
            y[0] = y[-1] = 0.
        path = OUTPUT/('S_'+key+'.wav')
        samples = np.round((y+(rng.random(len(y))-rng.random(len(y)))/65536.)*32767.)
        sf.write(path, samples.astype(np.int16), RATE)
        assert np.max(abs(y)) < .816
        row = dict(key=key, source=source, lo=t0, hi=t1, pitch=shift, hz=[lo, hi],
                   overlap=fade, size=len(y), rate=RATE, rms=round(level(y), 2),
                   peak=round(20.*float(np.log10(np.max(abs(y)))), 3), wav=digest(path))
        if fade:
            edge = abs(y[-1]-y[0])
            row['seam'] = round(float(edge), 6)
            assert edge <= np.percentile(np.abs(np.diff(y)), 99.9)
        work['edits'].append(row)
        print(key, row['rms'], row['peak'], row.get('seam',''))

    take('WhiteSilk', 'Ravine', .146, 22.24, 60, 9200, -22., .955, 1.644)
    take('CupWater', 'Rill', .163, 15.11, 235, 9820, -22., .988, 1.276)
    take('RockDrop', 'Grotto', .164, 21.69, 271, 7270, -34., .932, .456)
    for stem, (src, group, lo, hi, target, speed) in CUTS.items():
        for i, (a, b) in enumerate(group, 1):
            take(stem+str(i), src, a, b, lo, hi, target, speed)
    INDEX.write_bytes((json.dumps(work, indent=2, ensure_ascii=False)+'\n').encode('utf8'))


def audit(seal=False):
    work = record()
    assets = work['edits']
    assert len(set(row['wav'] for row in assets)) == len(assets) == 15
    assert set(work['originals']) == {'Ravine', 'Rill', 'Grotto', 'Mala', 'Sweep', 'Folio'}
    for row in assets:
        assert row['source'] in work['originals']
        key = 'S_'+row['key']
        file = OUTPUT/(key+'.wav')
        if seal or file.exists():
            assert digest(file) == row['wav'], key
        stamp = digest(DEST/(key+'.uasset'))
        if seal:
            row['asset'] = stamp
        else:
            assert row['asset'] == stamp, key
    if seal:
        INDEX.write_bytes((json.dumps(work, indent=2, ensure_ascii=False)+'\n').encode('utf8'))
    print('3 loops and 12 different motions, 6 source recordings')


if __name__ == '__main__':
    options = argparse.ArgumentParser()
    mode = options.add_mutually_exclusive_group(required=True)
    for name in ['edit', 'seal', 'verify']:
        mode.add_argument('--'+name, action='store_true')
    args = options.parse_args()
    if args.edit:
        edit()
    else:
        audit(args.seal)
