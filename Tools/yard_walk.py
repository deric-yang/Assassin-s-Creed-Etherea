"""Walk all thresholds in White Alley, including the secondary doors.

This is a real third-person walk after borrowing the mask. Each door gets
a key from the construction data. A route mark on the floor above a doorway
does not count. The reverse run starts outside the opposite entrance.
"""
import argparse
from collections import defaultdict
import json
from math import dist
from pathlib import Path
import re

from pale_yards import BED, HEAD, NOOK, PORTS, ROOMS

# Do not put a floor jump in the middle of a flight. Mark its two landings.
PAPER = (
    (-206.32, 57.58), (-206.32, 69.03), (-204.9, 69.03), (-204.9, 84.45),
    (-197.25, 84.45), (-197.25, 87.28), (-195.68, 87.6), (-195.65, 92.43),
    (-197.18, 93.44), (-197.136, 99.32), (-197.26, 102.61),
)
POND = (
    (-193.76, 102.6), (-193.76, 125.82), (-211.77, 126.12), (-211.77, 136.6),
    (-193.76, 136.6), (-193.76, 125.82), (-206.18, 125.82), (-206.18, 113.46),
    (-218.6, 113.46), (-218.6, 126.12), (-206.18, 126.12), (-206.18, 113.46),
    (-204.9, 113.46), (-204.9, 91.7), (-204.9, 81), (-211.73, 81),
    (-211.73, 87),
)
GALLERY = (
    (-211.73, 98.05), (-211.73, 101.5), (-249.82, 101.5), (-256.98, 102.46),
)
BARN = (
    (-261, 102.46), (-261, 122.17), (-256.03, 122.17), (-255.82, 136.7),
    (-238.967, 136.7), (-238.97, 126.12), (-249.82, 126.12), (-249.82, 101.5),
)
TIMBER = (
    (-256.97, 101.51), (-256.97, 96), (-258.12, 94.73), (-258.12, 90.69),
    (-257, 88.4), (-257, 81), (-249.82, 81), (-249.82, 101.5),
    (-241.38, 101.55), (-241.38, 98.19), (-242.721, 97.92), (-242.884, 95.3),
    (-241.263, 94.22), (-241.215, 90.554), (-242.96, 89.2), (-242.96, 81),
    (-249.82, 81), (-249.82, 69.03), (-238.97, 69.03), (-238.97, 81),
    (-249.82, 81), (-249.82, 113.46),
)
CLAY = (
    (-227.6, 113.46), (-227.6, 101.5), (-235.87, 100), (-227.6, 101.5),
    (-227.6, 69.03), (-227.6, 81), (-223.46, 81), (-223.46, 88.13),
    (-226.97, 89.26), (-227.1, 94.2), (-222.868, 95.62), (-222.819, 97.61),
    (-222.1, 97.76), (-222.1, 101.5), (-204.9, 101.5), (-204.9, 81),
    (-227.6, 81), (-227.6, 69.03),
)
GATES = (
    (-238.97, 69.03), (-244.81, 69.03), (-244.81, 57.1),
)


def landings(back=False):
    legs = [(PAPER + POND, BED), (GALLERY + BARN + TIMBER, NOOK), (CLAY, BED), (GATES, NOOK)]
    points = [(x, y, z) for line, z in legs for x, y in line]
    return points[::-1] if back else points


def doors():
    for r in ROOMS:
        for side, at, _, _, gaps in r.edges():
            for i, (left, right) in enumerate(gaps, 1):
                # The archive opens directly onto a climbing stair.
                yield (f'{r.name}.{side}{i}', int(side in 'NS'), at, left, right, r.z)
    for i, (left, right) in enumerate(PORTS):
        yield (('West','East')[i], 1, HEAD, left, right, [NOOK, BED][i])


def crossings(points):
    # A chord between nearby ground marks must cross the actual door plane
    # at foot level. The UE test must also reach each mark under locomotion.
    passed = defaultdict(list)
    missing = []
    for name, axis, at, left, right, height in doors():
        for j, (a, b) in enumerate(zip(points, points[1:])):
            if (a[axis] - at)*(b[axis] - at) >= 0:
                continue
            t = (at-a[axis])/(b[axis]-a[axis])
            across = a[1-axis] + t*(b[1-axis]-a[1-axis])
            if min(right-across, across-left) < .36:
                continue
            z = a[2] + t*(b[2]-a[2])
            # Both ends of the diagonal between the two marks around
            # a landing are on the actual floors. The stair ends .14 m
            # south of the doorway, not at the second mark.
            if abs(z-height) <= (.68 if name == 'WhiteArchive.S1' else .27):
                passed[name].append((j, 1 if b[axis] > a[axis] else -1))
        if not passed[name]:
            missing.append(name)
    if missing:
        raise ValueError(f'Missing thresholds: {missing}')
    return passed


def plan(back=False):
    pts = landings(back)
    crossings(pts)
    rows = [
        'place - -153 5.93 .034 180 -8', 'run - -171.68 5.93 0',
        'go - -171.7 3.72 -.285 .18 .24 4 -12 -90',
        'use -', 'wait - .48', 'mask - 0',
        'place - %g %g %g 90 -8' % pts[0], 'wait Outer 5.17',
    ]
    for i, p in enumerate(pts[1:], 1):
        marker = 'Door%02d' % i if i % 4 == 0 or p[2] != pts[i-1][2] else '-'
        rows.append(f'go {marker} %g %g %g .156 .205 18' % p)
    rows.append('wait Exit 1.23')
    return rows


def verify(back, route, log):
    pts = landings(back)
    rows = plan(back)
    if rows != route.read_text(encoding='ascii').splitlines():
        raise ValueError('Different route')
    report = json.loads((route.parent/'report.json').read_text(encoding='utf-8-sig'))
    if (not report['pass'] or report['resets'] or report['blocked'] or report['null_rhi']
            or report['on_foot'] != len(pts)+1 or report['completed'] != len(rows)):
        raise ValueError(f'Check the route report in {route.parent}')
    lines = re.findall(r'BIAN dawn [\d.]+ #(\d+) (.+?) at X=(\S+) Y=(\S+) Z=(\S+) mode (\d+)',
                       log.read_text(encoding='utf-8-sig', errors='replace'))
    if [(int(k), name) for k,name,*_ in lines] != list(enumerate(rows)):
        raise ValueError('Route log is incomplete or from a different trial')
    pos = []
    for k, name, x, y, z, mode in lines:
        if int(k) < 8:
            continue
        here = tuple(float(coord)/100 for coord in (x,y,z))
        index = len(pos)
        # The next tick logs the foot after the last step of the previous
        # leg. Retain a small allowance for this ground step.
        if mode != '0' or dist(here, pts[index]) > .245:
            raise ValueError(f'Check landing {index}: {here} wanted {pts[index]}, movement {mode}')
        pos.append(here)
    actual = crossings(pos)
    for door, legs in crossings(pts).items():
        if not set(legs).intersection(actual[door]):
            raise ValueError('Approach changed at '+door)
    length = sum(dist(a,b) for a,b in zip(pos, pos[1:]))
    print(f'{len(ROOMS)} rooms, {len(actual)-len(PORTS)} doors, {len(PORTS)} street gates, '
          f'{len(pos)} marks, {length:.2f} m along observed chords, reverse={back}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('route', type=Path)
    parser.add_argument('--back', action='store_true')
    parser.add_argument('--check', type=Path, metavar='LOG')
    args = parser.parse_args()
    if args.check:
        verify(args.back, args.route, args.check)
    else:
        with args.route.open('x', encoding='ascii') as f:
            for line in plan(args.back):
                print(line, file=f)
