"""Daylight regression for the four-storey hall seen from 16 fixed cameras.

Look below the nearest ridge. If the walls are culled, far brighter haze
shows through a row of pillars while the charcoal roof remains visible.
This checks that particular failure, not the appearance of every tier.
"""
import argparse
from pathlib import Path
import re
from statistics import median
from PIL import Image

# Horizontal crop through the hall. The western views pass the dark pagoda,
# so use the half of the roof which stays clear in those frames.
LANES = {
    "WhiteCrop": (40, 52), "Above": (43, 56),
    "Last": (39, 48), "Late": (39, 48), "Back": (43, 56),
    "West": (39, 46), "Lost": (38, 45)
}


def sample(path):
    deltas = {}
    for camera, (left, right) in LANES.items():
        with Image.open(path / (camera+'.png')) as f:
            if abs(f.width*9 - f.height*16) > 16 or f.width < 1280:
                raise ValueError(f'Check 16:9 framing for {camera}')
            def patch(top, bottom):
                # Estimate the median of mean RGB values. Use rows of the
                # original pixels, avoiding resampling or saving any images.
                pixels = f.load()
                return median(sum(pixels[x, y][:3])/3.0
                              for y in range(round(f.height*top/100), round(f.height*bottom/100), 2)
                              for x in range(round(f.width*left/100), round(f.width*right/100), 2))
            deltas[camera] = patch(51, 60)-patch(35, 40)
    return deltas


def inspect(folder, log=None):
    names = [line.split()[1] for line in (folder/'Walk.txt').read_text('ascii').splitlines()
             if line.startswith('view ')]
    if len(set(names)) != 16 or len(names) != 16:
        raise ValueError('Use the sixteen unmodified cameras in Design/Boatwalk/Distance.txt')
    for key in names:
        with Image.open(folder/(key+'.png')) as image:
            image.verify()
    if log is not None:
        trace = log.read_text('utf-8-sig', errors='replace')
        if not re.search(r'BIAN skyline before play 47 batches 45 meshes loaded=1\b', trace):
            raise ValueError('Inspect missing shell batches before first play')
        # Walk cues start with the game clock, including the animated cover.
        # The opening takes a further .824 s to fade out once it is ready.
        title = re.search(r'BIAN title unlock t=([\d.]+) frame=\d+ stable=1 subject=1 early=0\b', trace)
        first = re.search(r'BIAN dawn ([\d.]+) #\d+ view White ', trace)
        if not title or not first or title.start() > first.start() or float(first[1]) < float(title[1]) + 1.0:
            raise ValueError('Start the White view after the player and scene are ready and the cover is gone')
        if re.findall(r'BIAN shot (\w+) mips ', trace[first.start():]) != names:
            raise ValueError('Camera order or in-game screenshot trace incomplete')
    gap = sample(folder)
    print('Hall below ridge', ', '.join(f'{k} {v:+.1f}' for k, v in gap.items()))
    # Old daylight case, 1344 x 756: +10.3 to +24.0 in these seven crops,
    # fixed case: -6.7 to +0.2. Frames obscured by other towers, lacking
    # the ridge or approaching from near the hall still need visual review.
    bad = [k for k, value in gap.items() if value > 6.0]
    if bad:
        raise ValueError('Check for exposed fog underneath the eaves in '+', '.join(bad))
    print('Verified sixteen PNGs and checked seven views for exposed fog.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('--log', type=Path)
    args = parser.parse_args()
    inspect(args.folder, args.log)
