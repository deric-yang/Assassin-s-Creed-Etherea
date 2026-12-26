"""Read luminance off both sides of the player's back in the door probes.
Use separately from yard_walk. Dark pixels are a review cue, not path
validation. A torch or a white cloak can also affect these numbers.
"""
import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image


def readings(folder):
    report = json.loads((folder/'report.json').read_bytes())
    if report['null_rhi'] or not report['pass'] or report['blocked']:
        raise ValueError(folder)
    values = {}
    for png in sorted(folder.glob('Door[0-9][0-9].png')):
        with Image.open(png) as image:
            a = np.array(image.convert('L'))
        h, w = a.shape
        m = a[round(h*.58):round(h*.865)]
        s = np.hstack((m[:,round(w*.05):round(w*.296)], m[:,round(w*.63):round(w*.923)]))
        values[png.stem] = (float(np.median(s)), 100.*float(np.mean(s <= 8)))
    if len(values) < 20:
        raise ValueError('Need a complete rendered courtyard walk, including door plates')
    return values


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('--previous', type=Path)
    args = parser.parse_args()
    rows = readings(args.folder)
    old = {}
    if args.previous:
        if (args.previous/'Walk.txt').read_text() != (args.folder/'Walk.txt').read_text():
            raise ValueError('Only compare the same series of camera positions')
        old = readings(args.previous)
        if old.keys() != rows.keys():
            raise ValueError('Door marks differ')
    print('plate   median Y, percent of pixels <= 8')
    for k, (mid, low) in rows.items():
        prior = '%5.1f  %5.1f%%   ->   ' % old[k] if old else ''
        print(f'{k}  {prior}{mid:5.1f}  {low:5.1f}%')
    print('plates', len(rows), 'above 50%', sum(p > 50 for _, p in rows.values()))


if __name__ == '__main__':
    main()
