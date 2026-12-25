"""Summarize the physical follow camera against its unpredicted cap on the same arm.

Read a 30 or 60 Hz -PorchTrace log from Tools/play.ps1. The comparison is a
counterfactual on this exact sequence of available arm lengths, not a previous
build or a count of all visible shots. Independent lenses can still replace
the normal camera. In the court, use stage_sight.py with -RankTrace for
the subsequent orbit above the rims and for the live cloth check.
"""
from pathlib import Path
import argparse
import json
from math import dist, exp, hypot, isfinite


def read(log):
    with log.open(encoding='utf-8-sig', errors='replace') as f:
        for number, line in enumerate(f, 1):
            _, hit, rest = line.partition('BIAN awning ')
            if not hit:
                continue
            words = rest.split()
            if len(words) != 13:
                raise ValueError(f'Invalid sample at {number}')
            frame = int(words[0])
            values = [float(w) for w in words[1:]]
            length, cell, predicted, actual = values[:4]
            pivot, aim, camera = values[4:7], values[7:9], values[9:]
            if (not all(map(isfinite, values)) or actual < 1
                    or max(actual - predicted, predicted - cell, cell - length) > .15
                    or abs(actual - dist(pivot, camera)) > .31):
                raise ValueError(f'Check hard limits at frame {frame}')
            yield frame, length, cell, actual, pivot, aim, camera


def summarize(log, hz):
    roll = exp(-5.7/hz)
    old = 500.
    samples = []
    total = 0
    for t, length, cap, value, pivot, aim, camera in read(log):
        first = not total or t - last != 1 or dist(pivot, origin) >= 60
        delta = 0 if first else hypot(*((a-b+180) % 360 - 180 for a, b in zip(aim, prev)))
        if first or delta >= 42:
            old = 500.
        total += 1
        before = min(cap, length + (old - length)*roll)
        point = [a+(b-a)*before/value for a, b in zip(pivot, camera)]
        if not first and delta < 3.5*60/hz:
            samples.append([old-before, actual-value, dist(point, prior), dist(camera, eye)])
        last, origin, prev, prior, eye, old, actual = t, pivot, aim, point, camera, before, value
    if not samples:
        raise ValueError('No consecutive follow-camera samples. Check -PorchTrace and the route.')

    def summary(column):
        series = sorted(max(0., r[column]) for r in samples)
        return dict(peakCm=round(series[-1], 2),
                    p99Cm=round(series[int(.99 * (len(series)-1))], 2),
                    over50cm=sum(v > 50. for v in series))

    return dict(hz=hz, total=total, selected=len(samples),
                armRetraction=dict(unpredicted=summary(0), actual=summary(1)),
                cameraTravel=dict(unpredicted=summary(2), actual=summary(3)))



def practice_yard(log, hz):
    """A complete pass between the posts near the north stair on the River route."""
    rows = [row for row in read(log) if (
        10200 < row[4][0] < 10500 and 13512 < row[4][1] < 14200 and row[4][2] < 272
    )]
    if len(rows) < 2 * hz or max(r[4][1] for r in rows) < 14100 or min(r[4][1] for r in rows) > 13600:
        raise ValueError("Include the uninterrupted River run from the gong to the first stair")
    # ClearAwning omits physical arm lengths under 108 cm. A gap in this
    # stretch may mean a very short arm. Never count it as an all-clear.
    lost = sum(max(0, b[0] - a[0] - 1) for a,b in zip(rows, rows[1:]))
    shortest = min(r[3] for r in rows)
    below = sum(r[3] < 155 for r in rows)
    if lost or below:
        raise ValueError(f"Check the practice piles. {lost} missing frames, {below} short, minimum {shortest:.1f} cm")
    return dict(samples=len(rows), shortestCm=round(shortest,1), omitted=lost)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('log', type=Path)
    parser.add_argument('--hz', type=int, choices=[30, 60], required=True)
    parser.add_argument('--practice-yard', action='store_true', help='Require the River run between the piles')
    args = parser.parse_args()
    report = summarize(args.log, args.hz)
    if args.practice_yard:
        report["practiceYard"] = practice_yard(args.log, args.hz)
    print(json.dumps(report, indent=2))
