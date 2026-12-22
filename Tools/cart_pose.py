"""Check three seated drivers using the final UE pose sample.

The two benches and treads come from bian_traffic.cart. All distances are
vertical centimetres in the vehicle frame. Use the Flow body meshes for
trousers and boots, and the game's own hand and rein contacts for the grips.
"""
from pathlib import Path
import json
import csv
import re
import argparse
import numpy as np
from stride_replay import ROOT, replay, UE, SIGN
from stride_audit import measure, Note


def position(points, row, origin):
    # World poses in the authoring convention. The seated mesh faces -90
    # degrees relative to the vehicle. Discard the street's pitch and yaw.
    world = points @ UE * 100.
    xyz = np.column_stack([row.baseX, row.baseY, row.baseZ])
    x, y, z = (world - xyz[:, None, :]).transpose(2, 0, 1)
    angle = np.deg2rad(row.angle[:, None] + 90.)
    c, s = np.cos(angle), np.sin(angle)
    return np.stack((x*c + y*s, -x*s + y*c, z), axis=2) + origin


def contact(points, small):
    # Upper face of a sloping rectangular pad (normal offset half thickness).
    x0, z0, x1, z1, thick = ((45.5, 122.3, 75.2, 109.5, 3.7) if small else
                             (83.7, 118.4, 108.8, 106.2, 4.1))
    x, y, z = points.transpose(2, 0, 1)
    m = (z1 - z0) / (x1 - x0)
    length = np.hypot(1., m)
    edge = -.5*thick*m/length
    seat = (x >= x0+edge) & (x <= x1+edge) & (np.abs(y) < (36.85 if small else 56.4))
    height = z0 + m*(x - x0) + .5*thick*length
    result = [np.where(seat, z-height, 999.).min(axis=1)]
    for side in (-1, 1):
        top, start, stop, half = ((75.4, 88.45, 129.85, 35.7) if small else
                                  (74., 126.25, 178.15, 44.))
        supported = (x >= start) & (x < stop) & (side*y > 0.) & (np.abs(y) < half)
        if small:
            supported &= (x <= 108.75) | (x >= 109.55)
        result.append(np.where(supported, z-top, 999.).min(axis=1))
    return np.stack(result)


def assess(folder, key, name, rows):
    selected = [r for r in rows if int(r["id"]) == key]
    if not selected or not all(name in q["outfit"] for q in selected):
        raise ValueError("Unexpected skin for " + name)
    rig, pose = replay(folder.name, key, name, version="Flow", samples=selected)
    small = key == 228
    origin = [106., 0., 75.1] if small else [145., 0., 73.65]
    # Select all lower garment and leg vertices in the seated pose. The
    # hand and face variants change only the upper body of this base mesh.
    rest = rig.skin(rig.read("Stalls"), frame=0)[0]
    vertices = np.flatnonzero(rest[:, 1] < .70)
    results = []
    for i in range(0, pose.n, 40):
        take = slice(i, i+40)
        part = Note(P={k: v[take] for k, v in pose.P.items()},
                    Q={k: v[take] for k, v in pose.Q.items()})
        basis = Note(**{k: getattr(pose, k)[take] for k in ("baseX", "baseY", "baseZ", "angle")})
        results.append(contact(position(rig.skin(part, vertices), basis, origin), small))
    distances = np.hstack(results)
    limbs = [measure(rig, pose, side, arm) for side in SIGN for arm in (True, False)]
    return dict(frames=pose.n, vertices=len(vertices),
                reversed=sum(int(v["bad"]) for v in limbs), skew=sum(int(v["skew"]) for v in limbs),
                elbow_max=round(max(v["high"] for v in limbs[::2]), 3),
                seat=np.round([distances[0].min(), distances[0].max()], 3).tolist(),
                soles=np.round([distances[1:].min(), distances[1:].max()], 3).tolist())


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("case")
    cli.add_argument("--installed")
    cli.add_argument("--check", action="store_true")
    opts = cli.parse_args()
    if not all(re.fullmatch(r"[A-Za-z0-9_-]+", s) for s in (opts.case, opts.installed or "editor")):
        cli.error("Use a test identifier")
    root = ROOT / "QA/Standalone" / opts.installed if opts.installed else ROOT
    folder = root / "Saved/Checks" / opts.case
    report = json.loads((folder / "report.json").read_text(encoding="utf-8-sig"))
    with (folder / "Skeleton.csv").open(encoding="utf-8-sig") as f:
        rows = [v for v in csv.DictReader(f) if 227 <= int(v["id"]) <= 229]
    out = {}
    for key, who in enumerate(("Fisher", "Woodworker", "Hauler"), 227):
        out[who] = assess(folder, key, who, rows)
        print(who, out[who], flush=True)
    (folder / "Drivers.json").write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    if opts.check:
        assert report["pass"] and report["salt_holds"] >= 730 and report["rein_error"] < .4
        for name, rec in out.items():
            assert rec["frames"] >= 365 and rec["reversed"] == 0 and rec["skew"] == 0, (name, rec)
            assert max(map(abs, rec["seat"] + rec["soles"])) < 1., (name, rec)


if __name__ == "__main__":
    main()
