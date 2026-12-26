"""Check the calls reaching the 3D mixer in the Workrooms walk."""
import argparse
from collections import defaultdict
from pathlib import Path
import re

SPOTS = {
    (-205., 78.48, -24.92): "DryFringe",
    (-227.61, 83.2, -24.92): "PotRim",
    (-249.82, 101.5, -20.61): "WoodKey",
    (-248.7, 81., -20.61): "ChestLid",
    (-204.41, 126.87, -24.92): "DryFringe",
}


def moments(path):
    expected = None
    book_open = None
    times = []
    pages = []
    ears = defaultdict(list)
    for line in path.read_text(encoding="utf8", errors="replace").splitlines():
        if "BIAN dawn " in line:
            mark = re.search(r"BIAN dawn (\d+\.\d+) #\d+ (place|map) - (.*)", line)
            if not mark:
                continue
            when, what, rest = mark.groups()
            if what == 'place':
                expected = SPOTS.get(tuple(map(float, rest.split()[:3])))
            elif book_open is None:
                book_open = float(when)
            else:
                pages.append(float(when)-book_open)
                book_open = None
        elif "BIAN artisan " in line:
            name, clock, pitch, gain = line.partition('BIAN artisan ')[2].split()
            take = int(name[-1])
            key = name[:-1]
            assert key == expected and book_open is None, line
            assert .964 <= float(pitch) <= 1.03 and 0.04 < float(gain) <= .28, line
            assert 1 <= take <= 4 and take not in ears[key][-2:], line
            ears[key].append(take)
            # Rounded times are reported by the in-game log.
            when = float(clock)
            assert not times or when-times[-1] >= 3.309, line
            times.append(when)
    assert book_open is None and len(pages) == 1 and pages[0] > 23, pages
    assert set(ears) == set(SPOTS.values())
    assert all(len(set(takes)) >= 3 for takes in ears.values())
    print("BIAN workroom cues", dict(ears), "atlas silence (new work cues only)", round(pages[0], 2))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("log", type=Path)
    moments(ap.parse_args().log)
