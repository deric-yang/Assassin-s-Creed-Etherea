"""Compare recorded Fengle walks, then locate slow frames on the new floor route.

Usage: fengle_pace.py Eaves231 23111 23112 --before Eaves230 23011 23012 --meander 23113
The first tag covers Banquet, Listening and Bowls, the second Pale and Salon.
A frame is assigned to the pending walk instruction at the game-thread stamp.
These are end-to-end intervals, not render-thread or GPU timings.
"""
import argparse
import csv
import json
import re

from pace_review import ROOT, check, summarize

TRIALS = ('Banquet', 'Listening', 'Bowls', 'Pale', 'Salon')
PHASES = ('TheatreWay', 'InvitationWay', 'InSight', 'BathWay', 'FromStairs', 'High')


def load(archive, name, tag):
    if not all(re.fullmatch(r'[A-Za-z0-9_-]+', x) for x in (archive, name, tag)):
        raise ValueError('Use a build name and a route tag')
    case = f'heronDawnHUD{name}{tag}'
    base = ROOT / 'QA/Standalone' / archive
    folder = base / 'Saved/Checks' / case
    lines = (base / (case + '.log')).read_text(encoding='utf-8-sig', errors='ignore').splitlines()
    system = next(line for line in lines if line.startswith('LogInit: OS:'))
    args = next(line for line in lines if line.startswith('LogInit: Command Line:')).lower().split()
    required = {'-renderoffscreen', '-novsync', '-resx=1920', '-resy=1080',
                '-riverquiet', '-corelimit=6', '-riverfoley', '-rivertiming', '-rivertitles', '-norivershots'}
    if not required.issubset(args) or '-usefixedtimestep' in args:
        raise ValueError(f'Check resolution, timing and rendering flags for {case}')
    if not any('Build Configuration: Development' in line for line in lines) or not any(
            'Using Highest Feature Level of D3D12: SM6' in line for line in lines):
        raise ValueError(f'Expected Development DX12 SM6 on {case}')
    data = check(archive, case)
    if data['shot_count'] or not data['entrance']:
        raise ValueError(f'Use the ordinary title without image readback on {case}')
    walk = (folder / 'Walk.txt').read_text(encoding='utf-8-sig').splitlines()
    return folder, data['wall']['ready'], (system, '-lamphour' in args, walk)


def show(label, r):
    rate = r['frames'] * 1000 / r['ms']
    print(f"{label:<24s} {r['frames']:6d} {rate:6.2f}", *(f'{r[k]:7.2f}' for k in
          ('p50', 'p95', 'p99', 'max')), f"{r['over33']:5d} {r['over50']:5d}")


def floor_report(archive, tag):
    path, total, (_, _, walk) = load(archive, 'LoftMeander', tag)
    marks = [line.split()[1] for line in walk]
    start = [0] + [marks.index(label) for label in PHASES] + [len(walk) + 1]
    if any(b <= a for a, b in zip(start, start[1:])) or any(marks.count(p) != 1 for p in PHASES):
        raise ValueError('Check the hall walk phase boundaries')
    with (path / 'FrameTimes.csv').open(encoding='utf-8-sig', newline='') as source:
        first = json.loads((path / 'report.json').read_text(encoding='utf-8-sig'))['active_from']
        rows = [r for r in csv.DictReader(source) if int(r['row']) >= first]
    show('Meander', total)
    counted = 0
    for label, a, b in zip(('Approach',) + PHASES, start, start[1:]):
        region = [r for r in rows if a <= int(r['mark']) < b]
        if not region:
            raise ValueError('No observations in ' + label)
        counted += len(region)
        show('   ' + label, summarize(region, 'real_ms'))
    if counted != total['frames']:
        raise ValueError('Missing samples')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('trial', nargs=3, metavar='TRIAL')
    parser.add_argument('--before', nargs=3, metavar=('BUILD', 'TAG1', 'TAG2'))
    parser.add_argument('--meander', metavar='TAG')
    o = parser.parse_args()
    print('Build and walk            frames  fps     p50     p95     p99     max    >33   >50')
    for i, name in enumerate(TRIALS):
        def trial(values):
            return load(values[0], name, values[1 if i < 3 else 2])
        _, now, stamp = trial(o.trial)
        if o.before:
            _, prev, old = trial(o.before)
            if old != stamp:
                raise ValueError('Machine, lighting or route changed for ' + name)
            show(o.before[0] + ' ' + name, prev)
        show(o.trial[0] + ' ' + name, now)
    if o.meander:
        floor_report(o.trial[0], o.meander)


if __name__ == '__main__':
    main()
