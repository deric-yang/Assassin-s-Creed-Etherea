"""Check the centre of the player against the real lion cloth and measured treads.

Use -RankTrace in an offscreen playthrough of Ranks.txt. Three rays cross
the player at heights 111, 136 and 161 cm on the court floor. The dress
is a live triangle mesh. Caps and stems are conservative cylinders. This
does not cover the painted mask, skeletal bodies or possible side views.
"""
import argparse
from math import sqrt, hypot, isfinite, dist
from pathlib import Path

from forks import PILES, pile_survey

STANDS = [tuple(v * 100 for v in row) for row in PILES]


def blocked(here, eye):
    x, y, z = here
    dx, dy, height = (b - a for a, b in zip(here, eye))
    width = hypot(dx, dy)
    if width < .001:
        raise ValueError("Vertical camera")
    result = 0
    for a, b, top, radius in STANDS:
        xx, yy = a - x, b - y
        along = (dx * xx + dy * yy) / width
        across = abs(dy * xx - dx * yy) / width
        for r, lo, hi in ((radius * 1.022, top - 14, top + 1), (radius * .38, 3., top - 14)):
            if across > r:
                continue
            offset = sqrt(r * r - across * across)
            left, right = max(0., along - offset), min(width, along + offset)
            if left > right:
                continue
            for i, mark in enumerate([19, 44, 69]):
                start = z + mark
                slope = (height - mark) / width
                h1, h2 = start + slope * left, start + slope * right
                if max(h1, h2) >= lo and min(h1, h2) <= hi:
                    result |= (1 << i)
    return result


def review(log, hz, require=True, detail=False):
    rows = {}
    with log.open(encoding="utf-8-sig", errors="replace") as f:
        for line in f:
            _, found, values = line.partition("BIAN stageview ")
            if not found:
                continue
            row = [float(v) for v in values.split()]
            if len(row) != 14 or not all(map(isfinite, row)):
                raise ValueError("Bad trace line")
            rows[int(row[0])] = row
    if not rows:
        raise ValueError("No stage views")
    previous = None
    worst = [0, 0]
    missing = 0
    hits = [[], [], [], []]
    for k in sorted(rows):
        row = rows[k]
        here, before, after = row[1:4], row[4:7], row[7:10]
        covers = (blocked(here, before), blocked(here, after), int(row[12]), int(row[13]))
        for group, mask in zip(hits, covers):
            if mask:
                group.append((k, mask))
        if previous:
            if k == previous[0] + 1:
                worst[0] = max(worst[0], dist(after, previous[7:10]) * hz / 100)
                worst[1] = max(worst[1], abs(previous[11] - row[11]) * hz)
            else:
                missing += k - previous[0] - 1
        previous = row
    print(log.stem, len(rows), "readings,", missing, "missing, %.2f m/s, %.1f deg/s pitch" % tuple(worst))
    for name, group in zip(["pile before", "pile after", "cloth before", "cloth after"], hits):
        print(name, len(group), "samples,", sum(m == 7 for _, m in group), "with all three rays blocked")
        if detail and group:
            print("first hits in runs", [t for i, t in enumerate(group)
                  if i == 0 or group[i - 1][0] + 1 != t[0]][:14])
    # The Ranks walk is deliberately uninterrupted and includes a turn behind
    # the two posts by the gong followed by a sprint against the central row.
    if require and (missing or len(rows) < hz * 23 or len(hits[0]) < hz or
                    not any(10400 < v[1] < 10500 and 14360 < v[2] < 14460 and -92 < v[10] < -76 for v in rows.values()) or
                    not any(v[1] > 11100 for v in rows.values()) or
                    not any(v[2] < 13600 for v in rows.values())):
        raise ValueError("Run the entire Ranks walk at the given rate")
    if require and (hits[1] or hits[3]):
        raise ValueError("Check sight through pile or cloth")
    return hits


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", type=Path)
    parser.add_argument("--hz", type=int, choices=[20, 30, 60], required=True)
    parser.add_argument("--other-route", action="store_true", help="Report only, no Ranks checks")
    parser.add_argument("--detail", action="store_true")
    args = parser.parse_args()
    source = Path(__file__).resolve().parents[1] / "Source/Bianjing/RiverPileLines.inl"
    if source.read_text(encoding="utf8") != pile_survey():
        raise ValueError("Regenerate the practice rows from forks.export()")
    review(args.log, args.hz, not args.other_route, args.detail)
