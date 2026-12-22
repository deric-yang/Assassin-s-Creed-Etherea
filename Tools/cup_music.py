"""Three tuned ceramic cups. Synthetic modal transients, no recordings."""
from sow_sound import OUT, HZ, np, signal, sf, json, hashlib

SOURCE = 'Tools/cup_music.py'
CUPS = {'GongCup': 523.251, 'ShangCup': 587.330, 'ZhiCup': 783.991}


def tap(hz, take):
    rng = np.random.default_rng(round(hz * 10) + 819 * take)
    t = np.arange(round(1.58 * HZ)) / HZ
    # Near-degenerate pairs ring a little apart. Hard pressure on one
    # side of the rim slightly changes the attack without retuning it.
    shape = (.87, 1.12, .99, 1.04)[take]
    y = np.zeros_like(t)
    for ratio, gain, decay in ((1., 1., .352), (1.0037, .37, .252),
                               (2.643, .263, .134), (2.682, .132, .059),
                               (4.787, .112, .098), (7.13, .06, .063),
                               (8.64, .032, .017)):
        f = hz * ratio
        a = t * f + .00084 * f * (1. - np.exp(-t / .071))
        phase = rng.uniform(-.10, .10)
        mode = np.exp(-t / (decay * shape))
        y += gain * rng.uniform(.84, 1.11) * np.sin(2 * np.pi * (a + phase)) * mode
    def tick(low, high, life):
        filt = signal.butter(2, (low, high), 'bandpass', fs=HZ, output='sos')
        click = signal.sosfilt(filt, rng.normal(size=len(t)))
        return click * np.exp(-t / life) / click.std()
    y += .196 * tick(800, 8700, .0027) + .124 * tick(165, 770, .009)
    y *= (1. - np.exp(-t / .00047)) * np.clip((1.58 - t) / .1, 0, 1)
    return .78 * y / np.max(np.abs(y))


def prepare():
    manifest = OUT.parent / 'field_manifest.json'
    meta = [d for d in json.loads(manifest.read_text('utf8')) if d.get('source') != SOURCE]
    for name, hz in CUPS.items():
        for i in range(4):
            key = name + str(i + 1)
            wave = tap(hz, i)
            path = OUT / ('S_' + key + '.wav')
            sf.write(path, wave, HZ, subtype='PCM_16')
            meta.append(dict(name=key, channels=1, frequency=HZ, source=SOURCE, loop=False,
                             length=len(wave)/HZ, sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
    assert len(meta) == len({q['name'] for q in meta})
    manifest.write_text(json.dumps(meta, indent=1, ensure_ascii=False), encoding='utf8')


if __name__ == '__main__':
    prepare()
